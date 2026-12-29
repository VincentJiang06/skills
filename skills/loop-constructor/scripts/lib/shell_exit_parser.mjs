// JL-06: literal single-line guards only. Never execute checks or infer shell
// success. The fresh reader reviews compound commands, redirects and seen-red.
const RAW_NEWLINE_RE = /[\r\n\u0085\u2028\u2029]/;
export function hasRawNewline(raw) {
  return RAW_NEWLINE_RE.test(raw);
}

// Preserve offsets while hiding quoted and escaped characters. Track nested
// double-quoted command substitutions ("$( ... "..." ... )") and ANSI-C $'...'
// so inner quotes do not invert outer quote parity, while keeping empty-quote
// markers so 'true' / tr""ue remain distinct from bare tokens.
function visibleSyntax(s) {
  const stack = [];
  let visible = "";
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    const top = stack[stack.length - 1];
    if (top === "'") {
      if (ch === "'") stack.pop();
      visible += "_";
    } else if (top === "$'") {
      if (ch === "\\" && i + 1 < s.length) { visible += "__"; i++; }
      else { if (ch === "'") stack.pop(); visible += "_"; }
    } else if (top === "`") {
      if (ch === "\\" && i + 1 < s.length) { visible += "__"; i++; }
      else { if (ch === "`") stack.pop(); visible += "_"; }
    } else if (top === '"') {
      if (ch === "\\" && i + 1 < s.length) { visible += "__"; i++; }
      else if (ch === "$" && s[i + 1] === "(") { stack.push("$("); visible += "__"; i++; }
      else if (ch === "`") { stack.push("`"); visible += "_"; }
      else { if (ch === '"') stack.pop(); visible += "_"; }
    } else if (top === "$(" || top === "(") {
      if (ch === "\\" && i + 1 < s.length) { visible += "__"; i++; }
      else if (ch === "$" && s[i + 1] === "'") { stack.push("$'"); visible += "__"; i++; }
      else if (ch === "'") { stack.push("'"); visible += "_"; }
      else if (ch === '"') { stack.push('"'); visible += "_"; }
      else if (ch === "$" && s[i + 1] === "(") { stack.push("$("); visible += "__"; i++; }
      else if (ch === "(") { stack.push("("); visible += "_"; }
      else if (ch === "`") { stack.push("`"); visible += "_"; }
      else { if (ch === ")") stack.pop(); visible += "_"; }
    } else {
      if (ch === "\\" && i + 1 < s.length) { visible += "__"; i++; }
      else if (ch === "$" && s[i + 1] === "'") { stack.push("$'"); visible += "__"; i++; }
      else if (ch === "'") { stack.push("'"); visible += "_"; }
      else if (ch === '"') { stack.push('"'); visible += "_"; }
      else if (ch === "`") { stack.push("`"); visible += "_"; }
      else if (ch === "#" && (!i || /[ \t;|&()<>]/.test(visible[i - 1]))) { break; }
      else { visible += ch; }
    }
  }
  return visible;
}

export function stripUnquotedComments(raw) {
  return raw.slice(0, visibleSyntax(raw).length);
}

export function hollowCheckReason(raw) {
  if (typeof raw !== "string" || !raw.trim()) return "empty check";
  if (hasRawNewline(raw)) return "raw newline in single-line check";
  // Bash separates words on space/tab here. Other Unicode whitespace can
  // be part of a command name, even when JS trim() would discard it.
  const line = visibleSyntax(raw).replace(/^[ \t]+/, "");
  if (!line) return "comment-only check";
  if (/^(?:true|:|exit[ \t]+0)[ \t]*(?:;[ \t]*)?$/.test(line) ||
      /(?:\|\||;)[ \t]*(?:true|:)[ \t]*(?:;[ \t]*)?$/.test(line)) {
    return "bare no-op or trailing success mask";
  }
  // Split lists before checking the last pipe in each pipeline. Handle Bash 4+/zsh
  // `|&` stderr+stdout pipes, ignore `>|` clobber redirects and `case` pattern `|`.
  if (!/^set[ \t]+-(?:o|eo|euo)[ \t]+pipefail[ \t]*(?:;|&&)/.test(line)) {
    const isCaseLine = /\bcase[ \t]/.test(line) && /\besac\b/.test(line);
    for (const segment of line.replaceAll(">|", "> ").replaceAll("|&", "|").split(/\|\||&&|;/)) {
      const pipe = segment.lastIndexOf("|");
      if (pipe >= 0) {
        const tail = segment.slice(pipe + 1);
        if (isCaseLine && !segment.slice(0, pipe).includes("(") && /^[ \t]*(?:tee|wc|cat)[ \t]*\)/.test(tail)) continue;
        if (/^[ \t]*(?:tee|wc|cat)(?:$|[ \t<>])/.test(tail)) {
          return "tee/wc/cat pipe tail requires a leading set -o pipefail statement";
        }
      }
    }
  }
  return null;
}

// Boolean interface for the syntax regression suite, not an exit-status proof.
export function checkCannotFail(raw) {
  return hollowCheckReason(raw) !== null;
}
