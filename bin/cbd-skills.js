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
const opts = { target: "opencode", force: false, list: false, withBrand: false, names: [] };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "--list" || a === "-l") opts.list = true;
  else if (a === "--force" || a === "-f") opts.force = true;
  else if (a === "--with-brand-reference") opts.withBrand = true;
  else if (a === "--target" || a === "-t") opts.target = args[++i];
  else if (a === "--help" || a === "-h") { printHelp(); process.exit(0); }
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
