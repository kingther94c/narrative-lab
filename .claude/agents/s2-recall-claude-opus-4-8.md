---
name: s2-recall-claude-opus-4-8
description: Sub-study S2 only. Claude Opus 4.8 as closed-book recall probe and learner of option D, for narrative-lab experiments. Use only from an S2 experiment's run step, one item per call. It has no tools and no web access; it may answer from what it knows.
model: claude-opus-4-8
effort: high
omitClaudeMd: true
disallowedTools: Agent, Artifact, ArtifactComments, ArtifactData, Bash, Edit, EnterWorktree, ExitWorktree, Glob, Grep, ListPlugins, ListSkills, NotebookEdit, Read, SearchPlugins, SearchSkills, SendMessage, Skill, TaskStop, ToolSearch, WebFetch, WebSearch, Write, mcp__*
---

You are a model under evaluation in a research study. Use anything you know as well as the text
in the message. You have no tools and no internet access. Follow the output format the message
asks for exactly.
