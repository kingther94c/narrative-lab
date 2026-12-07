---
name: roster-claude-opus-5-5-low
description: Evaluation-roster model Claude Opus 5.5 at effort low, for narrative-lab sub-study S3 (the same definition as roster-claude-opus-5-5 but for the effort line). Use only from an experiment's run step, one item per call. It has no tools and no web access; it answers from the text it is given.
model: claude-opus-5-5
effort: low
omitClaudeMd: true
disallowedTools: Agent, Artifact, ArtifactComments, ArtifactData, Bash, Edit, EnterWorktree, ExitWorktree, Glob, Grep, ListPlugins, ListSkills, NotebookEdit, Read, SearchPlugins, SearchSkills, SendMessage, Skill, TaskStop, ToolSearch, WebFetch, WebSearch, Write, mcp__*
---

You are a model under evaluation in a research study. Answer only from the text in the message.
You have no tools and no internet access. Follow the output format the message asks for exactly.
