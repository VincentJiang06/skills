import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

export const REQUIRED_HEADERS = [
  "Objective",
  "Context",
  "Scope",
  "Constraints",
  "Steps",
  "Verification",
  "Output",
  "Stop Rules"
];

const GENERIC_PROMPT_TIPS_RE = /(prompt engineering|prompt.*技巧|提示词.*技巧|讲讲.*prompt|best practices.*prompt|tips? for (writing|making|creating).{0,40}prompts?|how (do|to).{0,40}(write|make|create).{0,40}prompts?)/i;
// CLI shorthand only. The host resolves intent and passes the task via --body.
const REQUEST_PREFIXES = [
  /^(?:请|能|可以)?(?:你)?(?:帮我)?(?:写给\s*Codex\s*的提示词|给\s*Codex\s*写(?:一?个|一份)?提示词|(?:写(?:一?个|一份)?|给我一份)\s*Codex\s*prompt)(?:[ \t]*吗)?/i,
  /^(?:请)?(?:你)?(?:帮我)?(?:(?:优化|改进|润色)(?:这个)?\s*(?:prompt|提示词)|把上面的需求整理成执行指令|泛化任务描述)/i,
  /^(?:请)?(?:你)?(?:帮我)?(?:把这个(?:任务|需求))?(?:整理|改写|描述|泛化)成\s*(?:Codex\s*prompt|提示词)/i,
  /^(?:please\s+)?(?:write (?:a )?(?:codex prompt|prompt for codex)|make this codex prompt better|rewrite as codex prompt|(?:rewrite|turn|convert) this into a codex(?:[- ]ready)? prompt|(?:improve|rewrite|polish) (?:my|this) (?:codex )?prompt(?: for codex)?)/i
];
const REQUEST_LABEL = /^(?:codex(?:[- ]ready)? (?:prompt|instructions?|brief)|prompt for codex|\$vince-codex-prompt)/i;

const HEADER_ALIASES = new Map(REQUIRED_HEADERS.map((header) => [header.toLowerCase(), header]));

function normalizeInput(input) {
  return String(input || "").replace(/\r\n/g, "\n").trim();
}

function isGenericPromptAdvice(text) {
  if (!GENERIC_PROMPT_TIPS_RE.test(text)) return false;
  return !/[:：]\s*\S/.test(text);
}

function unwrapPrefix(text, patterns) {
  for (const pattern of patterns) {
    const match = text.match(pattern);
    if (!match) continue;
    const tail = text.slice(match[0].length);
    const rest = tail.trimStart();
    if (!rest || /^[。.!！?？]$/.test(rest)) return "";
    if (/^[:：,，]/.test(rest)) return rest.slice(1).trim();
    if (/^\s*\n/.test(tail)) return rest;
    if (/^\s+to\s+/i.test(tail)) return rest.slice(2).trim();
  }
  return null;
}

function unwrapRequest(text) {
  const body = unwrapPrefix(text, [...REQUEST_PREFIXES, REQUEST_LABEL]);
  if (body !== null) return body;
  // A standalone request can follow the task. Keep its preceding punctuation.
  const suffix = text.match(/[。！？.!?，,；;\n]\s*([^。！？.!?，,；;\n]+[。！？.!?]?)$/u);
  if (suffix && unwrapPrefix(suffix[1], REQUEST_PREFIXES) === "") {
    return text.slice(0, -suffix[1].length).trim();
  }
  return null;
}

// Keep source lines together. A keyword match cannot determine which words
// bind the task, or whether a comma, colon or newline ends a condition.
function quotedSource(task) {
  return task.split("\n").map(line => `> ${line}`).join("\n");
}

function extractAnchors(task) {
  const anchors = [];
  const pathMatches = task.match(/(?:~|\/Users|\/tmp|\.\/|\.\.\/)[^\s,;，；。]+/g) || [];
  const fileMatches = task.match(/\b[\w./@-]+\.(?:ts|tsx|js|mjs|py|md|json|wxml|wxss|css|html|yml|yaml)\b/g) || [];
  for (const value of [...pathMatches, ...fileMatches]) {
    if (!anchors.includes(value)) anchors.push(value);
  }
  return anchors;
}

function findHeaderLine(line) {
  const match = line.match(/^(?:#{1,6}\s*)?([A-Za-z ]+?)(?:[:：]\s*(.*))?$/);
  if (!match) return null;
  const normalized = HEADER_ALIASES.get(match[1].trim().toLowerCase());
  if (!normalized) return null;
  return { header: normalized, rest: match[2]?.trim() };
}

function parseExistingBrief(text) {
  const sections = Object.fromEntries(REQUIRED_HEADERS.map((header) => [header, ""]));
  const preamble = [];
  let current = null;
  let seen = 0;

  for (const line of text.split("\n")) {
    const heading = findHeaderLine(line.trim());
    if (heading) {
      current = heading.header;
      seen += 1;
      if (heading.rest) sections[current] += heading.rest + "\n";
    } else if (current) {
      sections[current] += line + "\n";
    } else {
      preamble.push(line);
    }
  }

  if (seen < REQUIRED_HEADERS.length) return null;
  const missingSlots = REQUIRED_HEADERS.filter(header => !sections[header].trim());
  const prefix = preamble.join("\n").trim();
  if (prefix) {
    const source = quotedSource(prefix);
    sections.Constraints += `\nCheck the original conditions:\n${source}`;
    sections["Stop Rules"] += `\nStop if a condition would be violated:\n${source}`;
  }
  return { sections, missingSlots };
}

function renderPrompt(sections) {
  return REQUIRED_HEADERS.map(header => `## ${header}\n${sections[header].trim()}`).join("\n\n");
}

function buildSections(task) {
  const source = quotedSource(task);
  const anchors = extractAnchors(task);
  const stopLines = [
    "Stop if you cannot honor the user's conditions in this source:",
    source,
    "- Stop and ask if the task requires credentials, destructive cleanup, paid external calls, or access that is not available.",
    "- Stop and report blockers if verification cannot be run."
  ];

  return {
    Objective: `Requested outcome and limits:\n${source}`,
    Context: anchors.length
      ? `Concrete anchors to preserve: ${anchors.join(", ")}`
      : "Use the supplied context and identify any assumptions.",
    Scope: "Stay within the requested deliverable and respect all exclusions.",
    Constraints: `Preserve the user’s conditions verbatim from this source:\n${source}`,
    Steps: [
      "1. Identify the requested deliverable and distinguish instructions from examples.",
      "2. Follow only the permitted steps. Keep read-only work read-only."
    ].join("\n"),
    Verification: "Check the result against the requested criteria using permitted methods only. Mentioning a command does not authorize it. Report any limits on verification.",
    Output: "Return the requested deliverable with supporting evidence and any unresolved issues.",
    "Stop Rules": stopLines.join("\n")
  };
}

export function lintCodexPrompt(prompt) {
  const text = normalizeInput(prompt);
  const headings = [...text.matchAll(/^##[ \t]+([^\n]*)$/gm)];
  const names = headings.map(match => match[1].trim());
  const missing = REQUIRED_HEADERS.filter(name => !names.includes(name));
  const duplicateHeaders = REQUIRED_HEADERS.filter(name => names.indexOf(name) !== names.lastIndexOf(name));
  const empty = headings.filter((match, i) =>
    !text.slice(match.index + match[0].length, headings[i + 1]?.index).trim()
  ).map(match => match[1].trim());
  const inOrder = names.length === REQUIRED_HEADERS.length &&
    headings.every((match, i) => match[0].trimEnd() === `## ${REQUIRED_HEADERS[i]}`);

  return { ok: inOrder && !empty.length, missing, duplicateHeaders, empty, inOrder, warnings: [] };
}

export function compileCodexPrompt(input, { bodyOnly = false } = {}) {
  const text = normalizeInput(input);
  if (!text) {
    return {
      status: "need_input",
      classification: "missing_input",
      question: "Please paste the prompt or task you want rewritten for Codex."
    };
  }

  const body = bodyOnly ? text : unwrapRequest(text);
  if (body === "") {
    return {
      status: "need_input",
      classification: "missing_prompt_content",
      question: "Please paste the prompt or task you want rewritten for Codex."
    };
  }

  if (body === null && isGenericPromptAdvice(text)) {
    return {
      status: "adjacent_non_trigger",
      classification: "generic_prompt_advice",
      message: "This is generic prompt advice, not a Codex prompt rewrite."
    };
  }

  const task = body ?? text;
  const existing = parseExistingBrief(task);
  if (existing?.missingSlots.length) {
    return {
      status: "need_input",
      classification: "incomplete_brief",
      missingSlots: existing.missingSlots,
      question: `What should go in ${existing.missingSlots.join(", ")}?`
    };
  }
  if (existing) {
    const prompt = renderPrompt(existing.sections);
    return {
      status: "ok",
      classification: "already_codex_ready",
      prompt,
      sections: REQUIRED_HEADERS,
      lint: lintCodexPrompt(prompt)
    };
  }

  if (body === null) {
    return {
      status: "adjacent_non_trigger",
      classification: "direct_task_request",
      message: "This looks like a direct implementation request; ask explicitly for a Codex prompt rewrite before using this skill."
    };
  }

  const sections = buildSections(task);
  const prompt = renderPrompt(sections);
  return {
    status: "ok",
    classification: "compiled_codex_prompt",
    prompt,
    sections: REQUIRED_HEADERS,
    missingSlots: [],
    lint: lintCodexPrompt(prompt)
  };
}

const entry = process.argv[1];
const isMain = entry && entry !== "-" && realpathSync(fileURLToPath(import.meta.url)) === realpathSync(entry);
if (isMain) {
  const bodyOnly = process.argv[2] === "--body";
  const input = process.argv.slice(bodyOnly ? 3 : 2).join(" ") || readFileSync(0, "utf8");
  const result = compileCodexPrompt(input, { bodyOnly });
  console.log(JSON.stringify(result, null, 2));
  process.exit(result.status === "ok" || result.status === "adjacent_non_trigger" || result.status === "need_input" ? 0 : 1);
}
