# ComfyUI Civitai metadata

For each Civitai PNG export, record the final image's known generation data. Keep the traced process label when it is clear. Use `txt2img` as the Civitai export label when the process cannot be traced reliably or tracing it would be disproportionate. Leave unknown prompts, model hashes, LoRA strengths, and sampler settings absent, apart from Civitai's required `Steps: 0` compatibility marker. Pair that marker with `Sampler trace: unavailable`.
