# LangGraph Adapter

LangGraph workflows can compose skills under `skills/` as graph nodes alongside your own state stores and network profiles.

Graph nodes should call the existing scripts and read shared metadata instead of embedding copied skill logic.
