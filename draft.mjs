const tokens = text => new Set(text.toLowerCase().match(/[\p{L}\p{N}][\p{L}\p{N}+#]*(?:\.[\p{L}\p{N}]+)*/gu) || []);

export function draft({company,role,brief,sender,projects}) {
  if (![company, role, brief, sender].every(value => value.trim())) {
    throw Error("Enter a company, role, job description and sender.");
  }
  const keywords = tokens(role + " " + brief);
  const items = projects.split(/\r?\n/).filter(line=>line.trim()).map((line,i)=>{
    const parts = line.split("|").map(part=>part.trim());
    const [name, skills, url] = parts;
    if (!name || !skills || parts.length>3) throw Error("Use Name | skills | optional link on line " + (i+1));
    if (url) {
      try {
        const link = new URL(url);
        if (link.protocol !== "https:" || link.username || link.password) throw Error();
      } catch { throw Error("Use an HTTPS portfolio URL on line " + (i+1)); }
    }
    const matches = [...tokens(skills)].filter(word => keywords.has(word));
    return {name, skills, url, matches};
  });
  const selected = items.filter(item => item.matches.length)
    .sort((a,b)=>b.matches.length-a.matches.length).slice(0,2);
  const lines = [
    "Hi " + company + " team,",
    "I saw your opening for " + role + " and wanted to ask whether you would consider outside support for part of that work."
  ];
  if (selected.length) {
    lines.push("Here are examples that overlap with your requirements:\n" + selected.map(item =>
      "• " + item.name + " (" + item.skills + ")" + (item.url ? " — " + item.url : "")
    ).join("\n"));
  }
  lines.push("Would a brief conversation about your priorities for this role be useful?", "Best,\n" + sender);
  return {subject:"Project support for " + company + " · " + role, message:lines.join("\n\n"),
    matches:[...new Set(selected.flatMap(item=>item.matches))]};
}
