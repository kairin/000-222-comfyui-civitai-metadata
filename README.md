# Civitai metadata for ComfyUI PNGs

**[Go to 000-222-my-comfyui-nodes for the current implementation →](https://github.com/kairin/000-222-my-comfyui-nodes)**

Use **Civitai · Format Saved PNG** for new workflows. This repository documents the design and keeps the [original Krea 2 demo](docs/legacy-krea-demo.md) and [its results](docs/generated-output.md) for reference. You can skip this repository and SeeSee when you install the new formatter.

In the nodes repository, look for `custom_nodes/spark_civitai_export/` and the example `docs/native-civitai-export.json`. If these paths are absent, the checkout predates the formatter.

## Choose the source

**New image in ComfyUI.** Keep PNG metadata enabled. Connect the **images** output of native **Save Image** directly to the formatter subgraph. The node uses the saver ID to find the exact files for that run, including every batch member. Open the subgraph to inspect the report, JSON details and exact parameter text. The example uses an SDXL checkpoint. Select one installed on your system.

**Existing ComfyUI PNG.** Run this command from the root of the nodes repository. Replace `image.png` with the original file path. This route needs no running ComfyUI server, model weights or image generation.

```sh
uv run --no-project --with pillow python custom_nodes/spark_civitai_export/formatter.py image.png
```

If several native savers appear in the graph, add `--save-id 29` with the ID of the saver that wrote the image. Use `--output folder` to select another destination. The live node expects a direct **Save Image** connection. A **Load Image** connection alone does not supply the original saver record.

## How the two routes work

```mermaid
flowchart TD
    A[["ComfyUI · Save Image"]] --> B[("Original PNG on disk")]
    A -->|"images"| C[["Formatter subgraph<br/>Get filenames from this run"]]
    C -->|"Each saved file"| D["Read the original PNG"]
    B -.-> D
    E[("Existing ComfyUI PNG")] --> F[["Standalone formatter<br/>Use the supplied file path"]]
    F --> D
    D --> G{"Both graphs present and<br/>no prior export fields?"}
    G -->|Yes| H["Identify the saver and follow<br/>the selected image path"]
    H --> I{"Can the formatter resolve<br/>the sampler chain?"}
    G -->|No| X(["Stop and explain the problem<br/>Keep the source intact"])
    I -->|No| X
    I -->|Yes| J["Order passes from base to final<br/>Collect settings, prompts, models and LoRAs"]
    J --> K["Build parameters and readable prompt"]
    J --> L["Build spark_civitai JSON with warnings"]
    K --> M[["Insert two PNG text chunks<br/>Keep the original image data"]]
    L --> M
    M --> N[("Civitai folder<br/>One new PNG per source")]
    N -->|"ComfyUI"| O["Preview report, JSON and parameters"]
    N -->|"Command line"| P["Print output path and warnings"]
    classDef file fill:#efe8ff,stroke:#795ab4,color:#3a2863
    classDef check fill:#fff1c9,stroke:#c28814,color:#553600
    classDef task fill:#e5f1ff,stroke:#4679aa,color:#163a60
    classDef process fill:#d6f6ec,stroke:#007c67,color:#06483c
    classDef warning fill:#ffebe4,stroke:#c16140,color:#772f1a
    class B,E,N file
    class G,I check
    class A,D,H,J,K,L,O,P task
    class C,F,M process
    class X warning
```

Both routes write a separate PNG in a `Civitai` folder beside the source by default. The formatter preserves all original chunks byte for byte and chooses a free filename. It never uploads an image.

## What we learned

| Finding | Design decision |
| --- | --- |
| A native PNG holds two views of the graph. | Keep `workflow` for the editable canvas. Trace `prompt`, the API graph, for node IDs, links and settings. Neither is a complete execution log. |
| A canvas can contain inactive branches and several outputs. | Start at the saver that wrote this file. Resolve supported switches, branches and primitive inputs. Counting every sampler on the canvas can include unrelated work. |
| A second sampler can reuse the same model. | Follow connected KSampler and KSampler Advanced stages in order. Use the base pass for the summary. Record later passes and changed prompts separately. A later pass alone does not prove a distinct refiner model ran. |
| Model family names make poor detection rules. | Read checkpoint and diffusion filenames from loader inputs. Record each active standard LoRA and its available model and CLIP strengths per pass. |
| A registry can omit a LoRA it cannot match. | Include readable generation details in the positive prompt, even for unregistered LoRAs. This preserves names and strengths in the file. It cannot force a resource match or make a site retain the text. |
| File identity requires evidence. | The live node uses available local metadata for hashes and version IDs. The standalone command does no local resource lookup. A filename alone cannot establish a registry ID. |
| A preview can hide differences in the final text. | Compare the readable report and JSON with the exact embedded `parameters` string. The time in the report covers formatting only. |

## What the copy contains

- **Original image, workflow and API prompt** let you reopen the graph in ComfyUI. You still need the referenced nodes and models to run it.
- **`parameters`** contains A1111-style text with the positive prompt, pass details, negative prompt, steps, sampler, scheduler, CFG, seed, size and available model, denoise and resource fields.
- **`spark_civitai`** contains the saver ID, ordered passes and warnings. The live JSON preview also shows file paths, sizes and timing.

**Review the copy before sharing.** Check prompts, filenames, service settings and other private data throughout the embedded workflow. Keep the original PNG.

## Verification and limits

The ComfyUI 0.48.2 tests covered a three-pass workflow, batch exports and previously saved PNGs. Checks confirmed unchanged pixels and original chunks, workflow reopening and readable LoRA details without a registry match. The published `@civitai/generation-metadata` parser (0.5.4) read the exported parameters. **Actual Civitai upload behavior remains unverified.** No image was uploaded.

The formatter rejects missing `prompt` or `workflow` data, existing `parameters` or `spark_civitai` fields, ambiguous saver selection and unsupported sampler paths. Use the original native PNG. The legacy demo's `Steps: 0` fallback applies only to the old saver.

Dynamic prompts, custom samplers, merged paths and provider-generated images may leave gaps or prevent export. Inspect warnings and compare the pass list with the source graph. Test representative saved PNGs from each architecture before a library-wide rollout. The legacy Krea results establish what the older saver captured. They do not establish coverage for the new formatter.
