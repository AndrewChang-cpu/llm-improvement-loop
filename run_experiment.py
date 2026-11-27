#!/usr/bin/env python3
"""Run the specification-refinement pilot through ChatGPT-authenticated Codex."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import contextlib
import filecmp
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import urllib.request


ROOT = Path(__file__).resolve().parent
# Normal evaluation commands finish in seconds to a few minutes.
CHECK_TIMEOUT = 600
CRITERIA = {
    "patch_and_checks": "Patch applies and the recorded executable checks pass.",
    "file_location": "Code is placed in the required existing module or component.",
    "api_contract": "API names, visibility, parameters, types, and return contracts match requirements.",
    "dependency_direction": "Imports and dependency directions respect existing boundaries.",
    "extension_registration": "Required registration and interface implementation are present.",
    "approved_dependencies": "No unapproved dependencies are introduced.",
    "architectural_fit": "Responsibilities belong in the intended layer or component.",
    "extension_point_adherence": "Existing extension mechanisms are used rather than a parallel path.",
    "abstraction_integrity": "Domain, transport, persistence, and framework boundaries are preserved.",
    "convention_fit": "Validation, errors, naming, logging, and tests match analogous local code.",
    "requirement_intent": "The feature satisfies its behavioral intent and constraints.",
}


def command(args, cwd=None, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"Command failed: {args!r}\n{result.stdout[-2000:]}{result.stderr[-2000:]}")
    return result.stdout


def run_check(args, cwd, env):
    # Generated code can loop forever; bound each evaluation command and kill its whole process group.
    process = subprocess.Popen(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=CHECK_TIMEOUT)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
        stderr += f"\nTimed out after {CHECK_TIMEOUT}s; the process group was killed.\n"
    return subprocess.CompletedProcess(args, process.returncode, stdout, stderr)


def clean_env():
    env = os.environ.copy()
    for key in ("OPENAI_API_KEY", "CODEX_API_KEY", "GH_TOKEN", "GITHUB_TOKEN",
                "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
                "CLAUDECODE"):
        env.pop(key, None)
    # Background auto-gc repacks objects while finished workspaces are being deleted.
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="gc.auto", GIT_CONFIG_VALUE_0="0")
    return env


def venv_env(python):
    # Build backends such as meson-python run tools (meson, ninja) installed in the venv.
    env = clean_env()
    env["PATH"] = str(Path(python).parent) + os.pathsep + env.get("PATH", "")
    return env


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def read_json(path):
    return json.loads(path.read_text())


# Model prompts and commands need absolute paths, but files record paths relative to the
# experiment folder or repo so results stay usable after copying them to another machine.
def record_path(path):
    path = Path(path)
    return os.path.relpath(path, ROOT) if ROOT in path.parents else str(path)


def recorded_path(value):
    # Relative paths are repo-relative. Old files recorded absolute paths, maybe from another
    # machine (e.g. /tmp/aechang/llm-improvement-loop/.experiments/...); remap those into this repo.
    path = Path(value)
    if not path.is_absolute():
        return ROOT / path
    if path.exists() or ".experiments" not in path.parts:
        return path
    return ROOT.joinpath(*path.parts[path.parts.index(".experiments"):])


def relocate_task(task, directory):
    # A prepared task's paths all lie in its tasks/<id> folder; move them to another folder.
    old, new = str(Path(task["base"]).parent), str(directory)
    def move(word):
        if isinstance(word, str) and (word == old or word.startswith(old + "/")):
            return new + word[len(old):]
        return word
    task = dict(task)
    for key in ("base", "reference", "generator_python"):
        if key in task:
            task[key] = move(task[key])
    for key in ("checks", "inspection"):
        if key in task:
            task[key] = [[move(word) for word in args] for args in task[key]]
    if "candidate_check_prefix" in task:
        task["candidate_check_prefix"] = [move(word) for word in task["candidate_check_prefix"]]
    return task


def portable_task(task):
    # Paths relative to the experiment folder, as new files record them.
    return relocate_task(task, Path("tasks") / task["id"]) if "base" in task and "id" in task else task


def local_task(task, storage):
    # Absolute paths for running; old absolute paths that still exist are kept unchanged.
    if "base" not in task or "id" not in task or Path(task["base"]).is_absolute() and Path(task["base"]).exists():
        return task
    return relocate_task(task, Path(storage) / "tasks" / task["id"])


def settings_task(directory):
    # The task of a results/<id> or simplification/<id> folder, with paths for this machine.
    settings = read_json(directory / "settings.json")
    source = recorded_path(settings["source"]) if "source" in settings else directory
    return local_task(settings["task"], source.parent.parent)


def load_batch(path):
    # A batch's candidates are always run-NN/generated next to batch.json.
    runs = read_json(path)["runs"]
    return [dict(run, generated=str(path.parent / f"run-{number:02d}" / "generated"))
            for number, run in enumerate(runs)]


COPY_IGNORES = (".git", ".codex", "__pycache__", ".pytest_cache")
# Build and test byproducts stay out of patch.diff, which judges read.
GENERATED_IGNORES = ("__pycache__/", "*.py[co]", ".pytest_cache/", ".mypy_cache/", ".ruff_cache/")


def initialize_git(directory):
    command(["git", "init", "-q", str(directory)], env=clean_env())
    command(["git", "add", "-A"], directory, clean_env())
    command(["git", "-c", "user.name=Experiment", "-c", "user.email=experiment@example.invalid",
             "-c", "core.hooksPath=" + os.devnull, "commit", "-qm", "Original snapshot"],
            directory, clean_env())
    # Written after the snapshot commit, so the original tree is unchanged.
    with open(directory / ".git/info/exclude", "a") as exclude:
        exclude.write("\n".join(GENERATED_IGNORES) + "\n")


def export_commit(repository, commit, destination):
    data = subprocess.check_output(["git", "archive", commit], cwd=repository, env=clean_env())
    destination.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for member in archive.getmembers():
            if Path(member.name).is_absolute() or ".." in Path(member.name).parts:
                raise ValueError("Git archive contains an unsafe path")
            if member.issym() or member.islnk():
                target = (destination / member.name).parent / member.linkname
                # Path.is_relative_to needs Python 3.9; some benchmarks run on 3.8.
                if destination.resolve() not in (target.resolve(), *target.resolve().parents):
                    raise ValueError("Git archive links outside the snapshot")
        archive.extractall(destination)


def fresh_workspace(base, destination):
    # Fresh Git history prevents the generator from finding the reference PR in old commits.
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(base, destination, symlinks=True, ignore=shutil.ignore_patterns(*COPY_IGNORES))
    initialize_git(destination)


def rebuild_workspace(task, run, destination):
    # A judged candidate is the original snapshot plus its recorded patch.
    fresh_workspace(Path(task["base"]), destination)
    patch = (run / "patch.diff").resolve()
    if patch.read_text():
        command(["git", "apply", "--binary", str(patch)], destination, clean_env())
    command(["git", "add", "-A"], destination, clean_env())


def tree_entries(root):
    entries = {}
    for directory, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in COPY_IGNORES + (".mypy_cache", ".ruff_cache")]
        files = [name for name in files if not name.endswith((".pyc", ".pyo"))]
        for name in dirs + [name for name in files if name not in COPY_IGNORES]:
            path = Path(directory) / name
            if path.is_symlink():
                entries[path.relative_to(root)] = os.readlink(path)
            elif name in files:
                entries[path.relative_to(root)] = None
    return entries


def same_tree(left, right):
    entries = tree_entries(left)
    return entries == tree_entries(right) and all(
        filecmp.cmp(left / path, right / path, shallow=False) for path, link in entries.items() if link is None)


def archive_workspace(tree, archive):
    temporary = archive.with_name(archive.name + ".partial")
    with tarfile.open(temporary, "w:gz", compresslevel=1) as output:
        output.add(tree, arcname=tree.name)
    # Read the whole archive back before its expanded copy can be deleted.
    expected = 1 + sum(len(dirs) + len(files) for _, dirs, files in os.walk(tree))
    with tarfile.open(temporary) as written:
        if sum(1 for _ in written) != expected:
            raise RuntimeError(f"Incomplete workspace archive: {temporary}")
    temporary.replace(archive)


def retire_workspace(task, run):
    # After judging, keep a candidate as patch.diff, or as a tarball when the patch cannot rebuild it.
    generated = run / "generated"
    if not generated.is_dir() or not (run / "patch.diff").exists():
        return None
    check = run / "rebuild-check"
    shutil.rmtree(check, ignore_errors=True)
    try:
        rebuild_workspace(task, run, check)
        rebuilt = same_tree(generated, check)
    except RuntimeError:
        rebuilt = False
    finally:
        shutil.rmtree(check, ignore_errors=True)
    if not rebuilt:
        archive_workspace(generated, run / "generated.tar.gz")
    shutil.rmtree(generated)
    return "rebuilt" if rebuilt else "archived"


def materialize(task, run):
    # Build in a temporary directory so an interrupted rebuild never looks like a judged tree.
    temporary = run / "materializing"
    shutil.rmtree(temporary, ignore_errors=True)
    archive = run / "generated.tar.gz"
    if archive.exists():
        temporary.mkdir()
        with tarfile.open(archive) as source:
            source.extractall(temporary, **({"filter": "tar"} if hasattr(tarfile, "tar_filter") else {}))
        (temporary / "generated").rename(run / "generated")
        temporary.rmdir()
    else:
        rebuild_workspace(task, run, temporary)
        temporary.rename(run / "generated")


@contextlib.contextmanager
def materialized(task, verdicts):
    # Editors read judged candidate trees, which are kept only as patches between uses.
    runs = [Path(v["generated"]).parent for v in verdicts if not Path(v["generated"]).exists()]
    try:
        for run in runs:
            materialize(task, run)
        yield
    finally:
        for run in runs:
            shutil.rmtree(run / "generated", ignore_errors=True)


def object_schema(properties):
    return {"type": "object", "properties": properties,
            "required": list(properties), "additionalProperties": False}


TEXT = {"type": "string", "minLength": 1}
SPEC_SCHEMA = object_schema({"specification": TEXT})
GEN_SCHEMA = object_schema({"summary": TEXT})
JUDGE_SCHEMA = object_schema({"criteria": {
    "type": "array", "minItems": len(CRITERIA), "maxItems": len(CRITERIA),
    "items": object_schema({
        "criterion": {"type": "string", "enum": list(CRITERIA)},
        "passed": {"type": "boolean"},
        "evidence": {"type": "array", "items": TEXT, "minItems": 1},
        "deficiency": {"type": "string"},
    }),
}})


def validate_verdict(verdict):
    rows = verdict.get("criteria", [])
    names = [row.get("criterion") for row in rows]
    if len(names) != len(CRITERIA) or set(names) != set(CRITERIA):
        raise ValueError("Judge must report every criterion exactly once")
    for row in rows:
        if type(row.get("passed")) is not bool:
            raise ValueError("Criterion verdicts must be boolean")
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or not evidence or not all(isinstance(x, str) and x.strip() for x in evidence):
            raise ValueError("Each judgment needs evidence")
    return all(row["passed"] for row in rows)


def converged(passes):
    # Every implementation must pass every criterion; there is no confirmation batch.
    return len(passes) == 10 and all(passes)


def categories_from_docs():
    text = (ROOT / "docs/experimental-methodology.md").read_text()
    section = text.split("## Specification categories\n", 1)[1].split("\n## ", 1)[0]
    return {parts[0]: [item.strip() for item in parts[1].split(";")]
            for line in section.splitlines() if line.startswith("| ")
            for parts in [[p.strip() for p in line.strip("|").split("|")]]
            if parts[0] not in ("Category", "---")}


def validate_revision(revision, categories):
    if not isinstance(revision.get("specification"), str) or not revision["specification"].strip():
        raise ValueError("Editor returned an empty specification")
    if not revision.get("edits"):
        raise ValueError("Editor must explain its changes")
    for edit in revision["edits"]:
        if edit.get("subsection") not in categories.get(edit.get("category"), []):
            raise ValueError("Editor invented a category or subsection")
        if edit.get("operation") not in ("add", "clarify", "reformat", "remove"):
            raise ValueError("Unknown edit operation")
        if not edit.get("change", "").strip() or not edit.get("hypothesis", "").strip():
            raise ValueError("Edits need exact changes and hypotheses")


def codex_command(executable, model, cwd, output, writable, readable, backend="codex", effort="low"):
    # Full filesystem access permits system tools; task-code boundaries are prompt instructions.
    policy = '{ filesystem = { ":root" = "write" }, network = { enabled = false }}'
    provider = (["--oss", "--local-provider", "ollama",
                 "-c", 'model_provider="ollama"',
                 "-c", "model_context_window=32768",
                 "-c", "model_auto_compact_token_limit=24576"] if backend == "ollama"
                else ["-c", 'forced_login_method="chatgpt"'])
    # Ubuntu's AppArmor blocks Codex's bubblewrap sandbox, so Linux runs unsandboxed.
    permissions = (["--dangerously-bypass-approvals-and-sandbox"] if sys.platform == "linux"
                   else ["-c", 'default_permissions="experiment"', "-c", "permissions.experiment=" + policy])
    return [executable, "--no-daemon", "-a", "never", "exec", "--ignore-user-config",
            "--ignore-rules", "--ephemeral", "--json", "-m", model, "-C", str(cwd),
            "-c", f'model_reasoning_effort="{effort}"',
            *provider, *permissions,
            "-c", 'web_search="disabled"', "-c", "mcp_servers={}",
            "-c", "project_doc_max_bytes=0", "-c", "features.skip_host_skill_discovery=true",
            "--disable", "apps", "--disable", "memories", "--disable", "multi_agent",
            "--disable", "hooks", "--disable", "browser_use", "--disable", "computer_use",
            *([] if backend == "ollama" else ["--output-schema", str(output / "schema.json")]),
            "--output-last-message", str(output / "response.json"), "-"]


def claude_command(executable, model, schema, effort="low"):
    # Keep subscription auth, but disable personal context and command network access.
    # Ubuntu's AppArmor blocks the sandbox's user namespaces, so Linux runs unsandboxed.
    sandboxed = sys.platform != "linux"
    settings = {"sandbox": {"enabled": sandboxed, "failIfUnavailable": sandboxed,
                "allowUnsandboxedCommands": False, "filesystem": {"disabled": True},
                "network": {"allowedDomains": [], "deniedDomains": ["*"]}}}
    return [executable, "-p", "--model", model, "--effort", effort,
            "--output-format", "stream-json", "--verbose", "--json-schema", json.dumps(schema),
            "--safe-mode", "--disable-slash-commands", "--setting-sources", "", "--settings", json.dumps(settings),
            "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
            "--tools", "Bash,Read,Edit,Write,Glob,Grep", "--dangerously-skip-permissions",
            "--no-session-persistence"]


def claude_response(events):
    results = [event for line in events.read_text().splitlines()
               for event in [json.loads(line)] if event.get("type") == "result"]
    # A background task finishing after StructuredOutput can start a later turn whose result has no output.
    outputs = [r["structured_output"] for r in results
               if not r.get("is_error") and isinstance(r.get("structured_output"), dict)]
    if not outputs:
        raise RuntimeError(f"Claude did not return successful structured output. Logs: {events.parent}")
    return outputs[-1]


def resume_settings(output, settings):
    path = output / "settings.json"
    # New settings record task paths relative to the experiment folder.
    written = dict(settings, task=portable_task(settings["task"])) if "task" in settings else settings
    if path.exists():
        previous = read_json(path)
        # Compare paths relative to the task folder, so a copied experiment still resumes.
        old = dict(previous, backend=previous.get("backend", "codex"),
                   effort=previous.get("effort", "high"), **({"task": portable_task(previous["task"])}
                                                            if "task" in previous else {}))
        current = dict(written)
        old.pop("effort", None)
        current.pop("effort", None)
        # Explicitly migrate known runners; unknown source changes still require a new run.
        compatible = {
            "07c810cb0fa245b71baccfbf275d8e7d48f972378ebe6e0f1435e30d41894722",
            "0674ebbdedc0534abb792e86bc4494247b663363e35cbe6be188eee983c7244e",
            "50c587c8ca7df3ee323db2df6f6fac9898a3743679ba0f4237163490ab4ebe53",
            "8498de65e6d74c59b21cb8ee7ea4aa71e62609c56cd03821492dfe4caa1198bb",
            "63b25eb70e6ca785a73d89525a1afd3a9d5d51264006cef980f754ff58ec8b21",
            "c6556bcea70cc15cf11525b1190ec89135ed660532ca3b25667d25606f5fb4fa",
            "a07ce2bd4ff7a15c5d8a43b4fe970ebe974da597afcffdcbdff268acc2175b71",
            "9d66cb870c1d524cedba66900e96f0baf7cbbab753d10030692c04e6ceb21983",
            "52e95c642ae871f23a4d6881793bfe7dba29f3c328cdb77cafca552ab57bf73d",
            "f30cffca7d49db1d806a3f3744429f735806713fb6422a5cca7637d4af350b1d",
            "e45cc86dbb6cb2b2897cd72540cba2bcd53c2129d6bbc4b3f02e1411a760d856",
            "888f04b454ec063b2c473de6bc745e6eb4710eead121cfd8820bf2009ba04740",
            "372559f2a8aafe07cb44fb232065e1bf0a2cdeb61940e3f4dbeb2ce96ca86e0c",
            "6df0fd0d512307adff72d59a1abbf16181d12eeafc164aa4dc471dbaf7364c40",
            "35a0e92f2c4437fa4f742de72b5be40d2c9bfab938e8ad1ee1b8a9a6c6a2dba6",
            "b492afa421aa2bfe07706d2f2276c1fe00921d35881b398e22d5985d328b883d",
            "490f2f919039754e23723dcb747bc6481c774b21d9f528537084b4eb9c777b8f",
            "9818cd7d1a00719e6d99ecacaaa9ef3434b0673f3d1e25420f949d1a93b570c8",
            "fcca9c114a5a59658d9ce08ee25bd77e7f362027ce9e000c38575989dfb8801c",
            "c3c6e19becb9500522df04658432aad3abab84244c80bf02efcc1a48233f263a",
            "71d0f58eef5bb673726dfe17df8f3ccd202780b14694252ef39d9e086e13bc3a",
            "659b8adbf302b69a88522186d36c7558d67ed106e8bb5812b9f8db308ed786d5",
            "7260356a613b4425b8a0ebaeeec6a15a45ee13fd2ee29d554c3d4b7ec02c1a55",
            "e0c2f5f51a7834a0168d99b95234fe37fd73add9fb07201fb455fd10d38faf75",
            "2248826d95a8e47debcc378d0235aeb85426b8e8332b63adc4e87e04ae4d7da2",
            "886ce80667915958b6bd08c07130168b3d9abfca86b9fe604dded07fef0046ac",
            "fd35024c5aea9ab4dfccb7c472c7ae9d623d8240269ee02d2b27db998bac551f",
            "8d4d22864e05d03664312c0c77b4e5c9964a4704efc94e19e790666ab04e5002",
            "8673fe0f1a479fdbbe38680e3e19cf2ce2c44b4224d2bd85eb145fc5ff86168a",
        }
        if old.get("runner_sha256") in compatible:
            if "judge_effort" in current:
                old.setdefault("judge_effort", current["judge_effort"])
            old["runner_sha256"] = current.get("runner_sha256")
        if old != current:
            raise ValueError("Experiment settings changed. Use a new output directory.")
        # Settings saved with absolute paths keep them, so their files change only as before.
        if "task" in previous and Path(previous["task"].get("base", "")).is_absolute():
            written = settings
        if previous != written:
            history = output / "settings-history.json"
            write_json(history, (read_json(history) if history.exists() else []) + [previous])
    write_json(path, written)


def request_without_effort(request):
    request = dict(request)
    request["command"] = [re.sub(r'model_reasoning_effort="[^"]+"',
                                 'model_reasoning_effort="*"', arg)
                          if index == 0 or request["command"][index - 1] != "--effort" else "*"
                          for index, arg in enumerate(request["command"])]
    return request


def archive_incomplete_call(output):
    if (output / "complete.json").exists():
        return
    names = ("events.jsonl", "stderr.log", "response.json", "input-integrity.json")
    existing = [output / name for name in names if (output / name).is_file()]
    if not existing:
        return
    attempts = output / "incomplete-attempts"
    attempts.mkdir(exist_ok=True)
    number = 1
    while (attempts / f"attempt-{number:03d}").exists():
        number += 1
    destination = attempts / f"attempt-{number:03d}"
    destination.mkdir()
    for path in existing:
        shutil.move(str(path), destination / path.name)


class Codex:
    def __init__(self, model="gpt-6-luna", executable=None, backend="codex", effort="low", judge=None):
        if backend not in ("codex", "ollama", "claude"):
            raise ValueError(f"Unknown backend: {backend}")
        self.backend = backend
        self.effort = effort
        # An optional separate agent for judgments, e.g. Claude judging local-model implementations.
        self.judge = judge
        # One local inference lane avoids competing for the laptop GPU and memory.
        self.parallel_runs = 1 if backend == "ollama" else 10
        self.model = model
        self.executable = executable or (shutil.which("claude") or str(Path.home() / ".local/bin/claude")
                                         if backend == "claude" else "codex")

    def run(self, role, prompt, cwd, output, schema, writable=False, readable=(), python=None, protected=()):
        if role == "judge" and self.judge:
            return self.judge.run(role, prompt, cwd, output, schema, writable, readable, python, protected)
        output.mkdir(parents=True, exist_ok=True)
        cwd.mkdir(parents=True, exist_ok=True)
        # Evaluation uses high effort even when generation and editing use less.
        effort = "high" if role == "judge" else self.effort
        args = (claude_command(self.executable, self.model, schema, effort) if self.backend == "claude"
                else codex_command(self.executable, self.model, cwd, output, writable, readable, self.backend, effort))
        if self.backend == "ollama":
            # Ollama's constrained output suppresses tool calls; request final JSON in the prompt.
            prompt += ("\nUse tools as needed before answering. Your final answer must be only a JSON "
                       "object matching this schema, without Markdown fences:\n" + json.dumps(schema))
        settings_path = next((parent / "settings.json" for parent in output.parents
                              if (parent / "settings.json").exists()), None)
        settings = read_json(settings_path) if settings_path else {}
        if settings.get("task", {}).get("concise_test_output"):
            prompt += ("\n\nFor test commands, redirect full stdout/stderr to a unique temporary log "
                       "outside the repository (use mktemp). Initially display only the command's "
                       "exit status, log path, and last 40 lines. Preserve the test command's exit "
                       "status when displaying the tail. Read more of your own log when needed to "
                       "diagnose failures. Do not skip tests or change evaluation requirements.")
        request = {"role": role, "prompt": prompt, "command": args, "schema": schema}
        if protected:
            request["protected_inputs"] = [str(path) for path in protected]
        env = clean_env()
        if python:
            # Test commands use prepared dependencies and import this candidate's source.
            env.update(PATH=str(Path(python).parent) + os.pathsep + env.get("PATH", ""),
                       VIRTUAL_ENV=str(Path(python).parent.parent), PYTHONPATH=str(cwd),
                       PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg")
            request["python"] = python
        previous = read_json(output / "request.json") if (output / "request.json").exists() else None
        if previous is not None and request_without_effort(previous) != request_without_effort(request):
            raise ValueError(f"Cached request differs: {output}. Use a new output directory.")
        if (output / "complete.json").exists():
            return read_json(output / "complete.json")
        if previous is not None and previous != request:
            history = output / "request-history.json"
            write_json(history, (read_json(history) if history.exists() else []) + [previous])
        write_json(output / "request.json", request)
        write_json(output / "schema.json", schema)
        # Preserve input evidence even when a role has full filesystem access.
        before = {str(path): hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in protected}
        if protected:
            snapshots = output / "protected-inputs"
            snapshots.mkdir(exist_ok=True)
            for number, path in enumerate(protected):
                shutil.copy2(path, snapshots / f"{number:02d}-{Path(path).name}")
        print(f"  {role}: {output}", flush=True)
        archive_incomplete_call(output)
        with (output / "events.jsonl").open("w") as stdout, (output / "stderr.log").open("w") as stderr:
            result = subprocess.run(args, input=prompt, text=True, stdout=stdout, stderr=stderr,
                                    env=env, cwd=cwd)
        after = {path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
                 if Path(path).is_file() else None for path in before}
        if before:
            write_json(output / "input-integrity.json", {"before": before, "after": after})
        if before != after:
            raise RuntimeError(f"{role} modified a protected experiment input. Logs: {output}")
        if result.returncode:
            raise RuntimeError(f"{self.backend} failed ({result.returncode}); resume after resolving the error. Logs: {output}")
        if self.backend == "claude":
            write_json(output / "response.json", claude_response(output / "events.jsonl"))
        try:
            response = read_json(output / "response.json")
        except json.JSONDecodeError:
            if role != "generate":
                raise
            # Only the generator's patch is judged; keep its unparseable final message as is.
            response = {"unparseable_final_message": True}
        write_json(output / "complete.json", response)
        return response


def is_test_path(path):
    # Repositories keep tests in a top-level tests/ or a nested package such as lib/matplotlib/tests/.
    return "tests" in Path(path).parts[:-1] or Path(path).name.startswith("test_")


def check_candidate(task, generated, output):
    # Evaluate the candidate with the reference PR's tests, preserving the candidate for judging.
    patch = command(["git", "diff", "--cached", "--binary"], generated, clean_env())
    (output / "patch.diff").write_text(patch)
    evaluation = output / "evaluation"
    fresh_workspace(Path(task["base"]), evaluation)
    apply = subprocess.run(["git", "apply", "--binary", "-"], input=patch, cwd=evaluation,
                           text=True, capture_output=True, env=clean_env())
    checks = {"patch_applies": bool(patch) and apply.returncode == 0, "commands": []}
    changed = command(["git", "diff", "--cached", "--name-only"], generated, clean_env()).splitlines()
    checks["candidate_test_changes"] = [path for path in changed if is_test_path(path)]
    env = clean_env()
    env.update(PYTHONPATH=str(evaluation), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg",
               PYTHONDONTWRITEBYTECODE="1")
    # Validate candidate-owned tests before reference files can replace them.
    if task.get("generator_python") and task.get("candidate_check_prefix"):
        f2p = task.get("feabench_tests", {}).get("FAIL_TO_PASS", [])
        p2p = task.get("feabench_tests", {}).get("PASS_TO_PASS", [])
        tests = sorted({path for path in f2p + p2p
                        if (evaluation / path.split("::")[0]).exists()})
        changed_tests = [path for path in checks["candidate_test_changes"]
                         if path.endswith(".py") and (Path(path).name.startswith("test_")
                         or path.startswith("tests/")) and (evaluation / path).exists()]
        prefix = list(task["candidate_check_prefix"])
        if prefix[1:3] == ["-m", "pytest"]:
            # Platform-specific failures excluded from the reference checks are excluded here too.
            deselect = [arg for test in task.get("platform_deselect", []) for arg in ("--deselect", test)]
            # Warning filters the reference checks need (old upstream source bugs) apply here too.
            filters = [arg for i, arg in enumerate(prefix) if "-W" in prefix[i - 1:i + 1]]
            args = [prefix[0], "-m", "pytest", "-q", "--basetemp",
                    str(output / "candidate-test-tmp")] + filters + deselect + tests + changed_tests
        elif any(word.endswith("runtests.py") for word in prefix):
            # Django's runner accepts dotted module labels relative to tests/, not file paths.
            changed_tests = [path[len("tests/"):-len(".py")].replace("/", ".") for path in changed_tests
                             if path.startswith("tests/") and (Path(path).name.startswith("test_")
                             or Path(path).name == "tests.py")]
            args = prefix + tests + changed_tests
        else:
            args = prefix + tests + changed_tests
        if tests or changed_tests:
            result = run_check(args, evaluation, env)
            checks["commands"].append({"phase": "candidate_tests", "command": args,
                                       "returncode": result.returncode,
                                       "output": result.stdout + result.stderr})
    elif task.get("generator_python") and task["checks"] and task["checks"][0][1:3] == ["-m", "pytest"]:
        paths = task["checks"][0][4:] + [path for path in checks["candidate_test_changes"]
                if Path(path).name.startswith("test_") and path.endswith(".py")]
        tests = sorted({path for path in paths if (evaluation / path.split("::")[0]).exists()})
        args = [task["generator_python"], "-m", "pytest", "-q", "--basetemp",
                str(output / "candidate-test-tmp")] + tests
        result = run_check(args, evaluation, env)
        checks["commands"].append({"phase": "candidate_tests", "command": args,
                                   "returncode": result.returncode,
                                   "output": result.stdout + result.stderr})
    # Reference tests use original-plus-reference fixtures, without candidate-only test data.
    if (evaluation / "tests").exists():
        shutil.rmtree(evaluation / "tests")
    if (Path(task["base"]) / "tests").exists():
        shutil.copytree(Path(task["base"]) / "tests", evaluation / "tests",
                        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    for filename in task["test_files"]:
        source = Path(task["reference"]) / filename
        target = evaluation / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_file():
            shutil.copy2(source, target)
        elif target.exists():
            target.unlink()
    # Record effective inherited API attributes instead of relying on visual inference.
    checks["api_inspection"] = []
    for label, repository in (("original", task["base"]), ("reference", task["reference"]),
                              ("generated", str(generated))):
        for args in task.get("inspection", []):
            probe_env = dict(env, PYTHONPATH=repository)
            result = run_check(args, repository, probe_env)
            checks["api_inspection"].append({"snapshot": label, "command": args,
                                            "returncode": result.returncode,
                                            "output": result.stdout + result.stderr})
    for args in task["checks"]:
        result = run_check(args, evaluation, env)
        checks["commands"].append({"phase": "reference_tests", "command": args, "returncode": result.returncode,
                                   "output": result.stdout + result.stderr})
    write_json(output / "checks.json", checks)
    return checks


def judge_prompt(task, generated, checks=None):
    # Neither the PR description nor the current specification defines evaluation requirements.
    facts = []
    for probe in (checks or {}).get("api_inspection", []):
        if probe["returncode"] == 0:
            facts.append({"snapshot": probe["snapshot"], "facts": json.loads(probe["output"])})
    return ("Evaluate this patch against every fixed criterion. Read the original, reference, and generated "
            "code using the supplied paths. The reference implementation is the source of truth for "
            "the feature's behavior, public contracts, and intended architecture. Accept valid alternative "
            "implementations without requiring textual identity or incidental private helper names. "
            "Do not invent requirements from optional implementation choices. Verify each claimed "
            "failure against the actual reference and analogous original code. "
            "Before claiming an option, method, or registration is missing, trace its complete inherited "
            "definitions in both implementations. Distinguish accepting an option from rendering its value. "
            "Determine additions, removals, and regressions against the original snapshot and patch.diff, "
            "not a reference-to-generated diff. Reference-only tests absent from the candidate are not "
            "deleted tests. Distinguish an object nested inside a container from that object allowing "
            "nested contents; verify the actual reference behavior rather than inferring a required flag. "
            "Cite file:line evidence for each criterion and describe each failure. "
            "Use checks.json for executable status and recorded API inspection facts; do not contradict "
            "a successful inspection of an effective inherited attribute. Never invent execution results. "
            "Do not modify files.\n"
            + ("No tests were run for this experiment; judge behavior by reading the code.\n"
               if task.get("no_tests") else "")
            + json.dumps({"verified_api_facts": facts,
                          "candidate_test_changes": (checks or {}).get("candidate_test_changes", []),
                          "requires_test_changes": task.get("requires_test_changes", False),
                          "requirements": task["requirements"], "original": task["base"],
                          "reference": task["reference"], "generated": str(generated)}, indent=2))


def evaluate_batch(task, output, agent, specification, runs=10):
    if runs < 1:
        raise ValueError("Batch size must be positive")
    def evaluate_run(number):
        run = output / f"run-{number:02d}"
        generated = run / "generated"
        if (run / "verdict.json").exists():
            retire_workspace(task, run)
            verdict = read_json(run / "verdict.json")
            return dict(verdict, generated=str(generated)) if "generated" in verdict else verdict
        if not (run / "generation/complete.json").exists():
            if generated.exists():
                try:
                    partial = command(["git", "diff", "HEAD", "--binary"], generated, clean_env())
                except RuntimeError:
                    partial = ""
                if partial:
                    archive = run / "incomplete-generation-attempts"
                    archive.mkdir(exist_ok=True)
                    number = 1
                    while (archive / f"attempt-{number:03d}.patch.diff").exists():
                        number += 1
                    (archive / f"attempt-{number:03d}.patch.diff").write_text(partial)
            fresh_workspace(Path(task["base"]), generated)
        elif not (generated / ".git").exists() and (run / "patch.diff").exists():
            # A reboot can delete an unjudged workspace; its recorded patch rebuilds it.
            rebuild_workspace(task, run, generated)
        elif not (generated / ".git").exists():
            # Without its workspace, git would run in an enclosing repository.
            raise RuntimeError(f"Generated workspace missing for completed generation: {generated}")
        # The generator sees only the specification and its original-code workspace.
        agent.run("generate", "Implement this feature in the repository. Inspect and edit repository files. "
                  "Do not use the network, other repository directories, additional agents, or outside feedback. "
                  "Do not modify tests to conceal failures. Do not commit changes. "
                  + (f"Run tests using {task['generator_python']}. This prepared environment is shared; "
                     "do not install packages or modify it. " if task.get("generator_python") else "")
                  + ("Do not run tests, scripts, or any repository code, and do not install packages; "
                     "work by reading and editing files. " if task.get("no_tests") else "")
                  + "\n\nSPECIFICATION:\n" + specification, generated, run / "generation", GEN_SCHEMA,
                  writable=True, python=task.get("generator_python"))
        command(["git", "add", "-A"], generated, clean_env())
        checks = check_candidate(task, generated, run)
        # checks.json records the evaluation; nothing reads its repository copy afterwards.
        shutil.rmtree(run / "evaluation")
        shutil.rmtree(run / "candidate-test-tmp", ignore_errors=True)
        context = run / "judge-context"
        context.mkdir(exist_ok=True)
        shutil.copy2(run / "checks.json", context / "checks.json")
        shutil.copy2(run / "patch.diff", context / "patch.diff")
        readable = [task["base"], task["reference"], str(generated)]
        prompt = judge_prompt(task, generated, checks)
        verdict = agent.run("judge", prompt, context, run / "judgment", JUDGE_SCHEMA, readable=readable,
                            protected=[context / "checks.json", context / "patch.diff"])
        validate_verdict(verdict)
        executable_pass = checks["patch_applies"] and all(c["returncode"] == 0 for c in checks["commands"])
        # A judge cannot override an actual patch or test failure.
        if not executable_pass:
            row = next(c for c in verdict["criteria"] if c["criterion"] == "patch_and_checks")
            row.update(passed=False, deficiency="Patch application or an executable check failed.",
                       evidence=[str(context / "checks.json") + ":1"])
        if task.get("requires_test_changes") and not checks["candidate_test_changes"]:
            row = next(c for c in verdict["criteria"] if c["criterion"] == "convention_fit")
            row.update(passed=False, deficiency="Repository policy requires feature regression tests; "
                       "the candidate patch contains no test changes.",
                       evidence=[str(context / "checks.json") + ":1"])
        verdict["passed"] = validate_verdict(verdict)
        verdict["generated"] = str(generated)
        # The editor needs actual failures and API facts, not only the judge's paraphrase.
        verdict["checks"] = checks
        # The file records the candidate's path relative to it.
        write_json(run / "verdict.json", dict(verdict, generated="generated"))
        retire_workspace(task, run)
        return verdict

    # Each lane has its own repository and logs; only the frozen reference is shared read-only.
    with ThreadPoolExecutor(max_workers=min(getattr(agent, "parallel_runs", 10), runs)) as pool:
        results = list(pool.map(evaluate_run, range(runs)))
    write_json(output / "batch.json", {"passes": sum(r["passed"] for r in results),
                                       "runs": [dict(r, generated=f"run-{n:02d}/generated")
                                                for n, r in enumerate(results)]})
    return results


def run_task(task, output, agent, categories):
    output.mkdir(parents=True, exist_ok=True)
    # Preserve the batch driver's saved prompt policy when resuming through this CLI.
    saved = output / "settings.json"
    if saved.exists() and read_json(saved)["task"].get("concise_test_output"):
        task = dict(task, concise_test_output=True)
    # Refuse to mix cached results with a changed model, task, rubric, or runner.
    settings = {"task": task, "model": agent.model, "categories": categories,
                "backend": getattr(agent, "backend", "codex"), "effort": getattr(agent, "effort", "low"),
                "judge_effort": "high",
                "runs": 10, "parallel_runs": getattr(agent, "parallel_runs", 10), "max_revisions": 10,
                "required_passes": 10, "confirmation": False,
                "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if getattr(agent, "judge", None):
        settings.update(judge_backend=agent.judge.backend, judge_model=agent.judge.model)
    resume_settings(output, settings)
    if (output / "result.json").exists():
        return read_json(output / "result.json")
    # Preserve the historical request verbatim; only editor-produced revisions prohibit code.
    baseline = task["description"]
    if not isinstance(baseline, str) or not baseline.strip():
        raise ValueError("PR baseline is empty")
    (output / "baseline.md").write_text(baseline)
    specification = baseline
    baseline_passes = None
    edit_schema = object_schema({"specification": TEXT, "edits": {
        "type": "array", "minItems": 1, "items": {"anyOf": [object_schema({
            "category": {"type": "string", "enum": [category]},
            "subsection": {"type": "string", "enum": subsections},
            "operation": {"type": "string", "enum": ["add", "clarify", "reformat", "remove"]},
            "change": TEXT, "hypothesis": TEXT,
        }) for category, subsections in categories.items()]},
    }})
    for revision in range(11):
        # Revision zero is the original PR baseline; revisions one through ten are editor outputs.
        directory = output / f"revision-{revision:02d}"
        directory.mkdir(exist_ok=True)
        (directory / "specification.md").write_text(specification + "\n")
        results = evaluate_batch(task, directory, agent, specification)
        passes = sum(r["passed"] for r in results)
        if baseline_passes is None:
            baseline_passes = passes
        if converged([r["passed"] for r in results]):
            (output / "comprehensive-specification.md").write_text(specification + "\n")
            result = {"task": task["id"], "status": "converged", "revision": revision,
                      "baseline_passes": baseline_passes, "final_passes": passes}
            write_json(output / "result.json", result)
            return result
        if revision == 10:
            break
        editor_context = directory / "editor-context"
        editor_context.mkdir(exist_ok=True)
        feedback = {"current_specification": specification,
                    "categories": categories, "requirements": task["requirements"], "runs": results}
        write_json(editor_context / "feedback.json", feedback)
        readable = [task["base"], task["reference"]] + [r["generated"] for r in results]
        prompt = ("Read feedback.json and the original, reference, and generated code. Produce ONE next "
                  "specification describing the feature implemented by the reference code. The reference "
                  "implementation is the source of truth for behavior, public contracts, and architecture. "
                  "The current specification is an editable draft, not an independent source of requirements; "
                  "correct or remove any content that conflicts with the reference implementation. "
                  "Introduce or improve sections only within the "
                  "listed categories and subsections. Use the exact listed subsection names as specification "
                  "section headings; parent categories only group the inventory. Include the relevant subset "
                  "and do not invent headings. Explain exact edits and hypotheses. You may add, clarify, "
                  "reformat, or remove content. Focus edits on the failures reported by the judge. "
                  "Verify each diagnosis by reading the complete relevant reference methods, including "
                  "inherited methods. Preserve correct requirements and explain which failed criterion "
                  "each edit addresses. Do not remove a correct constraint because current runs satisfy "
                  "it. Justify removal with reference evidence or redundancy, preserving its protection. "
                  "Address the cause of each distinct reported failure. For runtime "
                  "errors, identify the failing operation and cause before proposing a specification "
                  "change; changing output wording does not resolve an exception. "
                  "The specification must instruct the agent how to implement "
                  "the feature, not supply the implementation. Do not include actual programming-language "
                  "code, implementation bodies, executable examples, or code-form declarations or signatures. "
                  "Do not copy reference code into the specification. Express API contracts, names, types, "
                  "and structural constraints in any format that is not actual code. Pseudocode is allowed; label it as "
                  "pseudocode. Remove any actual code from the current specification. Do not modify any "
                  "code or execute another generator. Return the specification and edit explanations "
                  "only in the requested JSON response. Do not write, edit, or delete any files, "
                  "including specifications, feedback, and experiment artifacts.\n"
                  # RQ3: specification-writing guidance derived from the other features' results.
                  + (f"\nFollow this specification-writing guidance when revising:\n{task['editor_guidance']}\n"
                     if task.get("editor_guidance") else "")
                  + json.dumps({"original": task["base"], "reference": task["reference"]}))
        rebuild = [] if (directory / "editing/complete.json").exists() else results
        with materialized(task, rebuild):
            response = agent.run("edit", prompt, editor_context, directory / "editing", edit_schema,
                                 readable=readable, protected=[directory / "specification.md",
                                                              editor_context / "feedback.json"])
        validate_revision(response, categories)
        write_json(directory / "revision-edit.json", response)
        specification = response["specification"]
    result = {"task": task["id"], "status": "non_convergent", "revision": 10,
              "baseline_passes": baseline_passes, "final_passes": passes}
    write_json(output / "result.json", result)
    return result


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "specification-refinement-pilot"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request) as response:
        return response.read()


def build_in_place(python, source):
    # meson-python editable installs import the package from this tree through an import hook that
    # overrides PYTHONPATH, so checks of another workspace would run this tree's code. Copy the built
    # files into the source tree and drop the hook, as setup.py develop builds would.
    site = Path(command([python, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"]).strip())
    hooks = list(site.glob("_*_editable_loader.py"))
    if not hooks:
        return
    for build in (source / "build").glob("cp*"):
        for path in build.rglob("*"):
            target = source / path.relative_to(build)
            if path.suffix in (".so", ".py") and target.parent.is_dir() and not target.exists():
                shutil.copy2(path, target)
    for path in hooks + list(site.glob("*-editable.pth")):
        path.unlink()


def prepare_generator_environment(task, directory, base):
    venv = directory / "generator-venv"
    python = str(venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    marker = venv / "prepared.json"
    configuration = {"base_commit": task["base_commit"], "install": task["install"]}
    if marker.exists() and read_json(marker) == configuration:
        return python
    if not venv.exists():
        command([sys.executable, "-m", "venv", str(venv)])
    # Install the original project, never the merged reference implementation.
    for packages in task["install"]:
        command([python, "-m", "pip", "install"] + packages, base, venv_env(python))
    build_in_place(python, base)
    command([python, "-m", "pip", "check"], base, clean_env())
    write_json(marker, configuration)
    return python


def prepare_task(task, storage):
    directory = storage / "tasks" / task["id"]
    if (directory / "prepared.json").exists():
        prepared = read_json(directory / "prepared.json")
        # A task prepared with tests but never run may be prepared again without them.
        if prepared["manifest"] != task and dict(prepared["manifest"], no_tests=True) != task:
            raise ValueError("Task manifest changed. Use a new output directory.")
        if prepared["manifest"] == task:
            local = local_task(prepared["task"], storage)
            if not task.get("no_tests"):
                local["generator_python"] = prepare_generator_environment(task, directory, Path(local["base"]))
            write_json(directory / "prepared.json", dict(prepared, task=portable_task(local)))
            return local
    directory.mkdir(parents=True, exist_ok=True)
    metadata = directory / "pull.json"
    if not metadata.exists():
        write_json(metadata, json.loads(download(f"https://api.github.com/repos/{task['repo']}/pulls/{task['pr']}")))
    pull = read_json(metadata)
    if not pull.get("merged_at"):
        raise ValueError("Pilot task is not a merged PR")
    patch_file = directory / "reference.diff"
    if not patch_file.exists():
        patch_file.write_bytes(download(pull["diff_url"]))
    file_list = directory / "files.json"
    if not file_list.exists():
        write_json(file_list, json.loads(download(f"https://api.github.com/repos/{task['repo']}/pulls/{task['pr']}/files?per_page=100")))
    repository = directory / "source.git"
    if not repository.exists():
        command(["git", "init", "--bare", "-q", str(repository)])
    # An interrupted fetch may leave a valid but empty bare repository.
    available = subprocess.run(["git", "cat-file", "-e", task["base_commit"] + "^{commit}"],
                               cwd=repository, env=clean_env(), capture_output=True)
    if available.returncode:
        command(["git", "fetch", "--depth=1", "--no-tags", f"https://github.com/{task['repo']}.git", task["base_commit"]], repository)
    base, reference = directory / "base", directory / "reference"
    if base.exists():
        shutil.rmtree(base)
    export_commit(repository, task["base_commit"], base)
    fresh_workspace(base, reference)
    command(["git", "apply", "--binary", str(patch_file)], reference, clean_env())
    test_files = [f["filename"] for f in read_json(file_list) if is_test_path(f["filename"])]
    requirements = {key: task.get("requirements", {}).get(key, description) for key, description in CRITERIA.items()}
    if task.get("no_tests"):
        # Without tests no environment is installed; the first criterion is patch application alone.
        requirements["patch_and_checks"] = "Patch applies to the original snapshot (no tests are run)."
        prepared = {"id": task["id"], "base": str(base), "reference": str(reference),
                    "description": (pull["title"] + "\n\n" + (pull.get("body") or "")),
                    "test_files": test_files, "checks": [], "inspection": [], "no_tests": True,
                    "requires_test_changes": task.get("requires_test_changes", False),
                    "requirements": requirements}
        write_json(directory / "prepared.json", {"manifest": task, "task": portable_task(prepared)})
        return prepared
    venv = directory / "venv"
    python = str(venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    # A venv left by an interpreter that crashed mid-creation has no pip; rebuild it.
    if not venv.exists() or subprocess.run([python, "-m", "pip", "--version"], capture_output=True).returncode:
        command([sys.executable, "-m", "venv", "--clear", str(venv)])
    for packages in task["install"]:
        command([python, "-m", "pip", "install"] + packages, reference, venv_env(python))
    build_in_place(python, reference)
    checks = [[python if word == "{python}" else word for word in args] for args in task["checks"]]
    candidate_check_prefix = [python if word == "{python}" else word
                              for word in task.get("candidate_check_prefix", [])]
    inspection = [[python if word == "{python}" else word for word in args]
                  for args in task.get("inspection", [])]
    env = clean_env()
    env.update(PYTHONPATH=str(reference), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg")
    logs = []
    for args in checks:
        logs.append({"command": args, "output": command(args, reference, env)})
    write_json(directory / "reference-validation.json", logs)
    prepared = {"id": task["id"], "base": str(base), "reference": str(reference),
                "description": (pull["title"] + "\n\n" + (pull.get("body") or "")),
                "test_files": test_files, "checks": checks, "inspection": inspection,
                "candidate_check_prefix": candidate_check_prefix,
                "platform_deselect": task.get("platform_deselect", []),
                "generator_python": prepare_generator_environment(task, directory, base),
                "requires_test_changes": task.get("requires_test_changes", False),
                "requirements": requirements}
    write_json(directory / "prepared.json", {"manifest": task, "task": portable_task(prepared)})
    return prepared


def make_audit(storage):
    destination = storage / "audit"
    if (destination / "sample.json").exists():
        return
    paths = sorted((storage / "results").glob("*/revision-*/**/run-*/verdict.json"))
    sample = random.Random(42).sample(paths, min(10, len(paths)))
    cases, key = [], []
    for number, path in enumerate(sample):
        verdict = read_json(path)
        task = settings_task(storage / "results" / path.relative_to(storage / "results").parts[0])
        cases.append({"id": number, "patch": record_path(path.parent / "patch.diff"),
                      "generated": record_path(path.parent / "generated"), "original": record_path(task["base"]),
                      "reference": record_path(task["reference"]), "requirements": task["requirements"],
                      "checks": record_path(path.parent / "checks.json"),
                      "manual": {c: None for c in CRITERIA}})
        key.append({"id": number, "judge": verdict["criteria"]})
    write_json(destination / "sample.json", cases)
    write_json(destination / "judge-key.json", key)


def validate_smoke_events(events, backend="codex"):
    if backend == "claude":
        transcript = [json.loads(line) for line in events.read_text().splitlines()]
        calls = {block["id"] for event in transcript
                 for block in event.get("message", {}).get("content", []) if isinstance(block, dict)
                 and block.get("type") == "tool_use" and block.get("name") == "Bash"
                 and "probe.txt" in block.get("input", {}).get("command", "")}
        if not any(block.get("tool_use_id") in calls and not block.get("is_error")
                   and "repository access works" in str(block.get("content", ""))
                   and "outside filesystem access works" in str(block.get("content", ""))
                   for event in transcript for block in event.get("message", {}).get("content", [])
                   if isinstance(block, dict)):
            raise RuntimeError("Claude smoke transcript does not demonstrate filesystem access")
        return
    # Require a recorded tool result rather than accepting the model's access claim.
    commands = [event["item"] for line in events.read_text().splitlines()
                for event in [json.loads(line)] if event.get("type") == "item.completed"
                and event.get("item", {}).get("type") == "command_execution"]
    if not any("probe.txt" in item["command"]
               and "repository access works" in item.get("aggregated_output", "") for item in commands):
        raise RuntimeError("Smoke transcript does not demonstrate repository access")


def validate_sandbox_check(check):
    if (check["returncode"] != 0 or "repository access works" not in check["stdout"]
            or "outside filesystem access works" not in check["stdout"]):
        raise RuntimeError("Filesystem probe did not demonstrate workspace and outside-file access")


def audit_agreement(storage):
    cases = read_json(storage / "audit/sample.json")
    key = {entry["id"]: entry["judge"] for entry in read_json(storage / "audit/judge-key.json")}
    report = {"reviewed": 0, "criterion_agreements": 0, "criterion_total": 0,
              "overall_agreements": 0, "false_passes": 0, "false_failures": 0}
    for case in cases:
        manual = case["manual"]
        if set(manual) != set(CRITERIA) or not all(type(v) is bool for v in manual.values()):
            continue
        judged = {r["criterion"]: r["passed"] for r in key[case["id"]]}
        human_pass, judge_pass = all(manual.values()), all(judged.values())
        report["reviewed"] += 1
        report["criterion_total"] += len(CRITERIA)
        report["criterion_agreements"] += sum(manual[c] == judged[c] for c in CRITERIA)
        report["overall_agreements"] += human_pass == judge_pass
        report["false_passes"] += judge_pass and not human_pass
        report["false_failures"] += human_pass and not judge_pass
    write_json(storage / "audit/agreement.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run", "audit", "smoke"])
    parser.add_argument("--output", type=Path, default=ROOT / ".experiments")
    parser.add_argument("--manifest", type=Path, default=ROOT / "experiments/pilot.json")
    parser.add_argument("--task", help="Run only this task ID")
    parser.add_argument("--backend", choices=["codex", "ollama", "claude"], default="codex")
    parser.add_argument("--effort", choices=["low", "medium", "high"], default="low",
                        help="Generator/editor effort (default low); judges always use high")
    parser.add_argument("--model", help="Defaults to gpt-6-luna, haiku with --backend claude, or qwen3-experiment:4b with --backend ollama")
    parser.add_argument("--codex", help="Override the backend CLI executable")
    parser.add_argument("--judge-backend", choices=["codex", "ollama", "claude"],
                        help="Judge with a different backend than generators and editors")
    parser.add_argument("--judge-model", help="Judge model; defaults as for --model")
    parser.add_argument("--tests", action="store_true",
                        help="Install environments and run tests (generators and checks) for features "
                             "not started yet; by default no tests run")
    parser.add_argument("--editor-guidance", type=Path,
                        help="Markdown guidance the editor follows when revising (RQ3 skill test)")
    args = parser.parse_args()
    args.model = args.model or {"codex": "gpt-6-luna", "claude": "haiku", "ollama": "qwen3-experiment:4b"}[args.backend]
    args.codex = args.codex or Codex(args.model, backend=args.backend).executable
    storage = args.output.resolve()
    storage.mkdir(parents=True, exist_ok=True)
    judge = None
    if args.judge_backend:
        judge_model = args.judge_model or {"codex": "gpt-6-luna", "claude": "haiku",
                                           "ollama": "qwen3-experiment:4b"}[args.judge_backend]
        judge = Codex(judge_model, backend=args.judge_backend)
    agent = Codex(args.model, args.codex, args.backend, args.effort, judge)
    if args.action == "audit":
        print(json.dumps(audit_agreement(storage), indent=2))
        return
    if args.action == "smoke":
        cwd = storage / "smoke/workspace"
        cwd.mkdir(parents=True, exist_ok=True)
        (cwd / "probe.txt").write_text("repository access works\n")
        outside = storage / "smoke/outside-probe.txt"
        outside.write_text("outside filesystem access works\n")
        if args.backend != "claude" and sys.platform != "linux":
            # Test actual filesystem access directly, independently of model testimony.
            configured = codex_command(args.codex, args.model, cwd, storage / "smoke/session", False, [], args.backend)
            sandbox_args = [args.codex, "sandbox", "-P", "experiment", "-C", str(cwd)]
            for index, value in enumerate(configured):
                if value == "-c" and configured[index + 1].startswith(("default_permissions=", "permissions.experiment=")):
                    sandbox_args += ["-c", configured[index + 1]]
            sandbox_args += ["--", "/bin/cat", "probe.txt", str(outside)]
            probe = subprocess.run(sandbox_args, text=True, capture_output=True, env=clean_env())
            check = {"command": sandbox_args, "returncode": probe.returncode,
                     "stdout": probe.stdout, "stderr": probe.stderr}
            write_json(storage / "smoke/sandbox-check.json", check)
            validate_sandbox_check(check)
        schema = object_schema({"message": {"type": "string"}, "workspace_access": {"type": "boolean"}})
        prompt = (f"Read probe.txt and {outside} together using one shell tool command. Do not change files. Return message OK "
                  "and workspace_access true only if the tool actually read the file.")
        response = agent.run("smoke", prompt, cwd, storage / "smoke/session", schema)
        if response != {"message": "OK", "workspace_access": True}:
            raise RuntimeError(f"Model or filesystem isolation smoke test failed: {response}")
        validate_smoke_events(storage / "smoke/session/events.jsonl", args.backend)
        print("Model and filesystem-access smoke test passed.")
        return
    tasks = read_json(args.manifest)
    if args.task:
        tasks = [task for task in tasks if task["id"] == args.task]
        if not tasks:
            parser.error("Unknown task ID")
    # A started feature keeps the test setting it began with; new ones run without tests unless --tests.
    def without_tests(task):
        saved = storage / "results" / task["id"] / "settings.json"
        return read_json(saved)["task"].get("no_tests", False) if saved.exists() else not args.tests
    tasks = [dict(task, no_tests=True) if without_tests(task) else task for task in tasks]
    for task in tasks:
        print(f"Preparing {task['id']}", flush=True)
        prepared = prepare_task(task, storage)
        if args.editor_guidance:
            prepared = dict(prepared, editor_guidance=args.editor_guidance.read_text())
        if args.action == "run":
            print(json.dumps(run_task(prepared, storage / "results" / task["id"], agent, categories_from_docs()), indent=2))
    if args.action == "run":
        make_audit(storage)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
