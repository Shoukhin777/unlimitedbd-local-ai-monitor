# UnlimitedBD Local AI Monitor

Created and owned by Shoukhin.

Persist bounded local model-loading observations and report aggregate reported VRAM pressure and changes across samples.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

Use a new local database path. The synthetic example demonstrates the persisted workflow.

```sh
python tool.py example.json --db state.sqlite
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: A local SQLite state database, caller-supplied timestamped Ollama-style running model arrays, explicit VRAM budget and warning/critical basis-point thresholds.

Output: Latest aggregate model-reported size and VRAM bytes, pressure status, loaded/unloaded model names and bounded recent history.

Limitations: Monitors supplied model observations; does not query GPU sensors or guarantee actual GPU free memory. Model-reported VRAM may not equal device utilization. No model generation, loading, termination or inference benchmarks.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#LocalAi #Ollama #GpuMonitoring #Sqlite #Observability #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
