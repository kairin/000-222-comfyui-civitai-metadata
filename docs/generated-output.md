# Generated output

[Back to the README](../README.md)

| Generated starting image | Final output after both passes |
| --- | --- |
| [![Starting sailboat illustration with two sails and a muted mountain backdrop](assets/krea2-demo-generated-reference.png)](assets/krea2-demo-generated-reference.png) | [![Final sailboat illustration with brighter orange sails, snow-covered peaks, and a large orange sun](assets/krea2-demo-output.png)](assets/krea2-demo-output.png) |

[Download the final PNG with embedded metadata](assets/krea2-demo-output.png) · [View the generated starting image](assets/krea2-demo-generated-reference.png) · [Jump to the ComfyUI screenshot](#comfyui-metadata-screenshot)

> **Recorded file**
>

> `Civitai/Krea2_demo_00003_.png`
>
> **Engine** ComfyUI · **Process** img2img · **Size** 1024 × 1024

## ComfyUI metadata screenshot

[![ComfyUI close-up of the recorded JoyCaption prompt, both sampler passes, the final image, and the saved PNG parameters](assets/krea2-demo-captured-data.png)](assets/krea2-demo-captured-data.png)

[Open the full-size metadata screenshot](assets/krea2-demo-captured-data.png)

## Prompt enhancement and Pass 1

JoyCaption via `LlamaCppChat` recorded the model as `joycaption-q4`. Its response became the Pass 1 positive prompt.

> **Recorded positive prompt**
>
> digital illustration of a small sailboat with a white hull and a bright orange sail, sailing on a deep blue sea with white wave lines. Background features a series of light blue and white mountain peaks, with a large orange sun in the upper right corner. Simple, flat colors and clean lines. Minimalist style, no shading or gradients. Mountains and sea occupy the lower two-thirds of the image, while the sun and sky take up the upper third.

> **Recorded negative prompt**
>
> text, watermark, duplicate boats, distorted sails

## Pass 2 · Refinement

> **Recorded positive prompt**
>
> digital illustration of a small sailboat with a white hull and a bright orange sail, sailing on a deep blue sea with white wave lines. Background features a series of light blue and white mountain peaks, with a large orange sun in the upper right corner. Simple, flat colors and clean lines. Minimalist style, no shading or gradients. Mountains and sea occupy the lower two-thirds of the image, while the sun and sky take up the upper third.
>
> Refine the watercolor paper texture and soften the distant shoreline. Preserve the boat, composition and muted color palette.

> **Recorded negative prompt**
>
> text, watermark, oversharpened edges

Pass 2 recorded a negative prompt input. At CFG 1, the standard sampler skips negative guidance.

## Recorded sampler settings

| Setting | Pass 1 · Krea 2 Raw | Pass 2 · Krea 2 Turbo |
| --- | --- | --- |
| Model | `krea2_raw_bf16` | `krea2_turbo_fp8_scaled` |
| SHA-256 prefix | `f99bb0ff8e` | `eb4dd8c612` |
| Steps | 28 | 8 |
| CFG scale | 3.5 | 1 |
| Seed | `24681357` | `24681357` |
| Sampler | Euler | Euler |
| Scheduler | Simple | Simple |
| Denoising strength | 0.75 | 0.45 |
| Image size | 1024 × 1024 | 1024 × 1024 |

## Recorded LoRA strengths

| LoRA | SHA-256 prefix | Pass 1 | Pass 2 |
| --- | --- | ---: | ---: |
| Soft Watercolor · `softwatercolor` | `3805e8655f` | 0.65 | 0.45 |
| Rainy Window · `rainywindow` | `7063a6f15e` | 0.30 | 0.20 |
| Dark Brush · `darkbrush` | `f476ad1c06` | 0.20 | 0.15 |

## Exact PNG metadata

This is the literal `parameters` field read from the final PNG. The Civitai parser decoded the prompts, sampler settings, resource hashes, and LoRA strengths. Live Civitai resource matching was not tested.

<details>
<summary>Show the full recorded parameters</summary>

```text
digital illustration of a small sailboat with a white hull and a bright orange sail, sailing on a deep blue sea with white wave lines. Background features a series of light blue and white mountain peaks, with a large orange sun in the upper right corner. Simple, flat colors and clean lines. Minimalist style, no shading or gradients. Mountains and sea occupy the lower two-thirds of the image, while the sun and sky take up the upper third.
Negative prompt: text, watermark, duplicate boats, distorted sails
Steps: 28, Sampler: Euler, Schedule type: Simple, CFG scale: 3.5, Seed: 24681357, Size: 1024x1024, Model hash: f99bb0ff8e, Model: krea2_raw_bf16, Generator: ComfyUI, Hires steps: 8, Denoising strength: 0.45, Hires resize: 1024x1024, Refiner: krea2_turbo_fp8_scaled, Refiner hash: eb4dd8c612, Lora hashes: "softwatercolor: 3805e8655f, rainywindow: 7063a6f15e, darkbrush: f476ad1c06", Hashes: {"model": "f99bb0ff8e", "lora:softwatercolor": "3805e8655f", "lora:rainywindow": "7063a6f15e", "lora:darkbrush": "f476ad1c06", "refinermodel": "eb4dd8c612"}, Engine: ComfyUI, Pass 1 denoising strength: 0.75, Pass 1 LoRAs: [{"name":"softwatercolor","strength":0.65},{"name":"rainywindow","strength":0.3},{"name":"darkbrush","strength":0.2}], Pass 2 LoRAs: [{"name":"softwatercolor","strength":0.45},{"name":"rainywindow","strength":0.2},{"name":"darkbrush","strength":0.15}], Refiner prompt: "digital illustration of a small sailboat with a white hull and a bright orange sail, sailing on a deep blue sea with white wave lines. Background features a series of light blue and white mountain peaks, with a large orange sun in the upper right corner. Simple, flat colors and clean lines. Minimalist style, no shading or gradients. Mountains and sea occupy the lower two-thirds of the image, while the sun and sky take up the upper third.\nRefine the watercolor paper texture and soften the distant shoreline. Preserve the boat, composition and muted color palette.", Refiner negative prompt: "text, watermark, oversharpened edges", Refiner CFG scale: 1, Refiner seed: 24681357, Refiner sampler: Euler, Refiner schedule type: Simple, process: img2img, Prompt enhancer: joycaption-q4
```

</details>
