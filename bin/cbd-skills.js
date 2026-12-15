#!/usr/bin/env node
// cbd-skills — install Growth Skills Pack skills (npx github:codingbydefault/codedbydefault-growth-skills-pack)
// Port of install.sh: copies skills/<name>/ (SKILL.md at root) into the agent skills dir.
const { cpSync, existsSync, mkdirSync, readdirSync, rmSync } = require("fs");
const { join, dirname, resolve } = require("path");
const { homedir } = require("os");

const PKG_ROOT = resolve(__dirname, "..");
const SRC = join(PKG_ROOT, "skills");

const TARGETS = {
  opencode: join(homedir(), ".config/opencode/skills"),
  claude: join(homedir(), ".claude/skills"),
  codex: join(homedir(), ".codex/skills"),
  agents: join(homedir(), ".agents/skills"),
};

const args = process.argv.slice(2);
const opts = { target: "opencode", force: false, list: false, validate: false, withBrand: false, names: [] };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "--list" || a === "-l") opts.list = true;
  else if (a === "--force" || a === "-f") opts.force = true;
  else if (a === "--with-brand-reference") opts.withBrand = true;
  else if (a === "--target" || a === "-t") opts.target = args[++i];
  else if (a === "--help" || a === "-h") { printHelp(); process.exit(0); }
  else if (a === "--validate") opts.validate = true;
  else if (a.startsWith("--target=")) opts.target = a.slice("--target=".length);
  else if (!a.startsWith("-")) opts.names.push(a);
  else { console.error(`unknown option: ${a}`); process.exit(2); }
}

function printHelp() {
  console.log(`cbd-skills — Growth Skills Pack installer

Usage:
  npx github:codingbydefault/codedbydefault-growth-skills-pack [options] [skill ...]

Options:
  --list, -l                  list available skills and exit
  --validate                  check every skill (SKILL.md, frontmatter name = dir, description) and exit
  --target, -t <name>         opencode (default) | claude | codex | agents
  --force, -f                 overwrite skills that already exist
  --with-brand-reference      also copy brand-reference/ into the current directory
  --help, -h                  this help

Examples:
  npx github:codingbydefault/codedbydefault-growth-skills-pack --list
  npx github:codingbydefault/codedbydefault-growth-skills-pack brand-voice seo
  npx github:codingbydefault/codedbydefault-growth-skills-pack --target claude --force`);
}

const available = readdirSync(SRC, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .map((d) => d.name)
  .sort();

if (opts.list) {
  console.log(available.join("\n"));
  process.exit(0);
}

if (opts.validate) {
  const { readFileSync } = require("fs");
  let failed = 0;
  const check = (label, ok, detail = "") => {
    console.log(`${ok ? "PASS" : "FAIL"}  ${label}${detail ? " — " + detail : ""}`);
    if (!ok) failed++;
  };
  for (const n of available) {
    const file = join(SRC, n, "SKILL.md");
    if (!existsSync(file)) { check(`${n}/SKILL.md exists`, false); continue; }
    const fm = readFileSync(file, "utf8").match(/^---\n([\s\S]*?)\n---/);
    if (!fm) { check(`${n} frontmatter`, false, "missing --- block"); continue; }
    const name = fm[1].match(/^name:\s*(.+)$/m);
    const descM = fm[1].match(/^description:\s*(.*(?:\n[ \t]+.*)*)$/m);
    const descText = descM ? descM[1].replace(/^[>\-|+]*\s*/, "").replace(/\s+/g, " ").trim() : "";
    check(`${n} name = dir`, !!name && name[1].trim() === n, name ? name[1].trim() : "no name");
    check(`${n} description`, descText.length >= 40, descText ? `${descText.length} chars` : "missing");
  }
  check("LICENSE (MIT)", existsSync(join(PKG_ROOT, "LICENSE")));
  check("LICENSE-ECC.txt", existsSync(join(PKG_ROOT, "LICENSE-ECC.txt")));
  console.log(failed ? `\n${failed} check(s) failed` : `\nall checks passed (${available.length} skills)`);
  process.exit(failed ? 1 : 0);
}

const dest = TARGETS[opts.target];
if (!dest) {
  console.error(`unknown target "${opts.target}" (expected: ${Object.keys(TARGETS).join(", ")})`);
  process.exit(2);
}

const names = opts.names.length ? opts.names : available;
const unknown = names.filter((n) => !available.includes(n));
if (unknown.length) {
  console.error(`unknown skill(s): ${unknown.join(", ")}\navailable: ${available.join(", ")}`);
  process.exit(2);
}

mkdirSync(dest, { recursive: true });
for (const n of names) {
  const target = join(dest, n);
  if (existsSync(target)) {
    if (!opts.force) { console.log(`skip (exists): ${n}`); continue; }
    rmSync(target, { recursive: true, force: true });
  }
  cpSync(join(SRC, n), target, { recursive: true });
  console.log(`installed: ${n}`);
}

// Shared tool helpers (output-qa.py, brand_guard.py) so installed skills can run QA.
const toolsSrc = join(PKG_ROOT, "tools");
const toolsDest = join(dest, "_pack-tools");
if (existsSync(toolsSrc)) {
  const toolsAllowed = opts.names.length === 0 || opts.force || !existsSync(toolsDest);
  if (toolsAllowed) {
    if (existsSync(toolsDest) && opts.force) rmSync(toolsDest, { recursive: true, force: true });
    cpSync(toolsSrc, toolsDest, { recursive: true });
    console.log(`installed: _pack-tools/ -> ${toolsDest}`);
  }
}

if (opts.withBrand) {
  const brandSrc = join(PKG_ROOT, "brand-reference");
  const brandDest = resolve(process.cwd(), "brand-reference");
  if (existsSync(brandSrc)) {
    if (existsSync(brandDest) && !opts.force) console.log("skip (exists): brand-reference/");
    else {
      if (existsSync(brandDest)) rmSync(brandDest, { recursive: true, force: true });
      cpSync(brandSrc, brandDest, { recursive: true });
      console.log(`installed: brand-reference/ -> ${brandDest}`);
    }
  }
}
