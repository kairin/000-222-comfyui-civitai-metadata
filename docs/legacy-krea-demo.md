# Legacy Krea 2 demo

[Use the current PNG formatter](../README.md) for new workflows. The instructions below reproduce the original experiment.

The [How It Works workflow](../workflows/krea2-civitai-demo.json) takes an uploaded image, gets an enhanced prompt from a vision model, and runs two Krea 2 image-to-image passes. It saves a PNG with Civitai-readable generation parameters and displays the captured data on the ComfyUI canvas.

## Workflow diagram

```mermaid
%%{init: {"flowchart": {"rankSpacing": 22}}}%%
flowchart TB
    subgraph reference["Reference and prompt enhancement"]
        upload["Upload and resize reference PNG"] --> caption["JoyCaption via llama.cpp"]
        encoders["Shared Krea 2 text encoder and Qwen Image VAE"]
    end

    raw["Pass 1 · Krea 2 Raw<br/>Encode reference, sample with 3 LoRAs, decode"]
    turbo["Pass 2 · Krea 2 Turbo<br/>Encode Pass 1 image, sample with 3 LoRAs, decode"]

    upload -->|Reference pixels| raw
    caption -->|Enhanced prompt| raw
    caption -->|Enhanced prompt + refinement instructions| turbo
    encoders -.-> raw
    encoders -.-> turbo
    raw -->|Pass 1 image| turbo

    turbo -->|Final image| saver["Civitai saver<br/>Captures settings, model hashes and LoRA strengths"]
    caption -.->|Enhancer report| saver
    saver --> summaries["Enhancer and both pass readouts"]
    saver --> png["Final PNG with embedded parameters"]
    png --> readback["Exact parameters read from the saved PNG"]
```

See the [generated output and recorded data](generated-output.md) for the values captured in the demo run.

## Run the demo

1. Install this repository and [SeeSee Civitai Metadata](https://github.com/seesee75-commits/ComfyUI-SeeSee-Civitai-Metadata) in ComfyUI's `custom_nodes` directory. The saver uses SeeSee's graph tracer and PNG writer. The demo targets ComfyUI 0.47.0 and SeeSee commit `46f15c3dc563412f9f86cbc062059d93d195616e`.
2. Provide the `LlamaCppChat` node from the MSI32GB setup and a vision model available to its llama.cpp router. The demo selects `joycaption-q4`. If your router uses another alias, select it in the **Enhance prompt from reference** node. The image stays in your ComfyUI and llama.cpp setup. The llama.cpp node is a separate dependency and needs to be provisioned on a fresh install.
3. Install the weights below. Use the ComfyUI loader dropdowns to select the files if your model library uses nested folders.
4. Import the workflow. In **Reference & prompt enhancement**, upload and select the [generated sailboat reference](assets/krea2-demo-generated-reference.png). The [original illustration](assets/krea2-demo-reference.png) is also available as an alternate input. Queue the workflow.
5. Read the four capture panels, then use the final PNG from `ComfyUI/output/Civitai/` for Civitai.

| Model directory | File | Source |
| --- | --- | --- |
| `diffusion_models` | `krea2_raw_bf16.safetensors` | [Comfy-Org Krea 2 weights](https://huggingface.co/Comfy-Org/Krea-2/tree/588feaf955b08b9ac4723eeb751752ab045dba71/diffusion_models) |
| `diffusion_models` | `krea2_turbo_fp8_scaled.safetensors` | [Comfy-Org Krea 2 weights](https://huggingface.co/Comfy-Org/Krea-2/tree/588feaf955b08b9ac4723eeb751752ab045dba71/diffusion_models) |
| `text_encoders` | `qwen3vl_4b_fp8_scaled.safetensors` | [Comfy-Org Krea 2 text encoder](https://huggingface.co/Comfy-Org/Krea-2/tree/588feaf955b08b9ac4723eeb751752ab045dba71/text_encoders) |
| `vae` | `qwen_image_vae.safetensors` | [Comfy-Org Krea 2 VAE](https://huggingface.co/Comfy-Org/Krea-2/tree/588feaf955b08b9ac4723eeb751752ab045dba71/vae) |
| `loras` | `softwatercolor.safetensors` | [Krea Soft Watercolor](https://huggingface.co/krea/Krea-2-LoRA-softwatercolor/tree/12ff680b14a869b0e72f225bbdb237ad244b6a94) |
| `loras` | `rainywindow.safetensors` | [Krea Rainy Window](https://huggingface.co/krea/Krea-2-LoRA-rainywindow/tree/b071a8c4201655dcf175e9b5f8ab66db93525747) |
| `loras` | `darkbrush.safetensors` | [Krea Dark Brush](https://huggingface.co/krea/Krea-2-LoRA-darkbrush/tree/af7645f3502694cfc9fd69b9c2dca113344df33d) |

The built-in `CLIPLoader` uses type `krea2`. The vision model delivers prompt text. The Krea text encoder turns that text into the conditioning expected by both Krea diffusion models. Both passes use the same three official style LoRAs, with separate model strengths.

## What the canvas displays

The main canvas shows three subgraphs, the final image, and four metadata readouts. Use **Enter subgraph** to inspect the underlying nodes. The top-level boxes are pinned with 5 px gaps for screenshots.

| Panel | Captured data |
| --- | --- |
| **Captured prompt enhancer** | The model reported by `LlamaCppChat` and the prompt it returned. |
| **Captured Pass 1 settings and LoRAs** | Raw model and hash, three LoRAs and strengths, actual input prompts, seed, steps, CFG, sampler, scheduler, denoise, and size. |
| **Captured Pass 2 settings and LoRAs** | Turbo model and hash, its own LoRA strengths, the enhanced prompt plus the refinement instruction, its negative input, and its sampler settings. At CFG 1 the standard sampler skips negative guidance. |
| **Civitai parameters · read from the saved PNG** | The literal PNG `parameters` field, including the model and LoRA hashes, base settings, and refiner fields. |

The saver uses the executed graph for resource names and sampler settings. It embeds the actual prompt strings sent to the encoders. A resource appears in Civitai's resource list only if Civitai can match the file hash to an indexed version. Prompt enhancement and per-pass LoRA strengths are also available as additional fields in the PNG. Workflow embedding is off by default. Enable **embed_workflow** to embed the native ComfyUI graph and execution prompt as well.

**Save Image (Civitai Export)** uses the traced process when available and falls back to the `txt2img` export label. If the sampler trace is unavailable, the PNG contains its dimensions and a minimal Civitai record. `Steps: 0` is the compatibility marker required by the parser and is paired with `Sampler trace: unavailable`.

The workflow includes two custom node dependencies, `LlamaCppChat` and the saver in this repo. It uses ComfyUI's built-in nodes for the rest of the canvas and calls SeeSee from the saver.

## Verified demo run

[![ComfyUI workflow showing the three subgraphs, captured generation settings, final sailboat PNG, and metadata readback](assets/krea2-demo-workflow.png)](assets/krea2-demo-workflow.png)

[![Close-up of the recorded prompts, pass settings, LoRA strengths, and final PNG metadata in ComfyUI](assets/krea2-demo-captured-data.png)](assets/krea2-demo-captured-data.png)

[Open the full-size workflow screenshot](assets/krea2-demo-workflow.png) · [Captured data close-up](generated-output.md#comfyui-metadata-screenshot) · [Original output PNG with metadata](assets/krea2-demo-output.png)

[**Generated output and recorded data**](generated-output.md) shows the final image, exact prompts, per-pass settings, LoRA strengths, and embedded PNG metadata.

The sample completed both passes on MSI32GB. The Civitai metadata parser read the output PNG's prompts, sampler settings, two diffusion model hashes, three style LoRA hashes, and both sets of LoRA strengths. The run did not upload an image to Civitai.
