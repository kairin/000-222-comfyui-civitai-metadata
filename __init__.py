"""Two-pass Civitai metadata saver for ComfyUI."""

import json
import logging
from pathlib import Path
import sys

import folder_paths
from PIL import Image

log = logging.getLogger(__name__)


def metadata_modules():
    suffix = "ComfyUI-SeeSee-Civitai-Metadata.civitai_save"
    for name, module in tuple(sys.modules.items()):
        if name.endswith(suffix):
            formatter = sys.modules[name.rsplit(".", 1)[0] + ".a1111_format"]
            return module, formatter
    raise RuntimeError("Install ComfyUI-SeeSee-Civitai-Metadata before using this saver.")


def parameters_for_image(saver, fmt, node_id, dynprompt, prompt, size, texts, caption_report):
    adapter = saver._ComfyAdapter(dynprompt, prompt)
    graph = saver.Graph(adapter.get_node, adapter.get_runtime, adapter.get_class, adapter.find_file)
    generation = saver.trace(graph, str(node_id))
    if generation is None or len(generation.passes) != 2:
        raise ValueError("Expected two samplers upstream of the final image.")

    base, refiner = generation.passes
    base.positive, base.negative, refiner.positive, refiner.negative = texts
    if any(None in (stage.model, stage.steps, stage.cfg, stage.seed) for stage in generation.passes):
        raise ValueError("Could not trace the model or settings of both samplers.")

    def resource_info(resource):
        digest, _ = adapter.resource_info(resource)
        return digest, None

    parameters = saver.build_parameters(generation, *size, resource_info)
    head, details = parameters.rsplit("\n", 1)
    marker = ", Hashes: "
    if marker in details and refiner.model.filename != base.model.filename:
        details, hashes = details.rsplit(marker, 1)
        hashes = json.loads(hashes)
        digest, _ = resource_info(refiner.model)
        if digest:
            hashes["refinermodel"] = digest
        details += marker + json.dumps(hashes, ensure_ascii=False)

    def lora_weights(stage):
        return json.dumps([{"name": lora.name, "strength": lora.weight} for lora in stage.loras],
                          ensure_ascii=False, separators=(",", ":"))

    extra = [
        "Engine: ComfyUI",
        f"Pass 1 denoising strength: {fmt.fmt_number(base.denoise)}",
        f"Pass 1 LoRAs: {lora_weights(base)}",
        f"Pass 2 LoRAs: {lora_weights(refiner)}",
        f"Refiner prompt: {fmt.quote(refiner.positive)}",
        f"Refiner negative prompt: {fmt.quote(refiner.negative)}",
        f"Refiner CFG scale: {fmt.fmt_number(refiner.cfg)}",
        f"Refiner seed: {refiner.seed}",
        f"Refiner sampler: {fmt.quote(fmt.sampler_label(refiner.sampler))}",
        f"Refiner schedule type: {fmt.quote(fmt.scheduler_label(refiner.scheduler))}",
    ]
    latent = graph.inputs(base.node_id).get("latent_image")
    if isinstance(latent, (list, tuple)) and len(latent) == 2:
        source = graph.class_type(str(latent[0]))
        if source in {"VAEEncode", "VAEEncodeForInpaint"}:
            extra.append("process: img2img")
        elif source in {"EmptyLatentImage", "EmptySD3LatentImage", "EmptyQwenImageLatent"}:
            extra.append("process: txt2img")
    enhancer = ""
    if caption_report:
        report = json.loads(caption_report)
        if report.get("model") and not report.get("skipped"):
            enhancer = report["model"]
            extra.append(f"Prompt enhancer: {fmt.quote(enhancer)}")

    def pass_summary(label, stage):
        def hash_for(resource):
            digest, _ = resource_info(resource)
            return digest or "unavailable"

        loras = [
            f"  {lora.name} × {fmt.fmt_number(lora.weight)} [{hash_for(lora)}]"
            for lora in stage.loras
        ]
        return "\n".join([
            label,
            f"Model  {stage.model.name} [{hash_for(stage.model)}]",
            f"Steps  {stage.steps}    CFG  {fmt.fmt_number(stage.cfg)}    Seed  {stage.seed}",
            f"Sampler  {stage.sampler}    Scheduler  {stage.scheduler}",
            f"Denoise  {fmt.fmt_number(stage.denoise)}    Size  {size[0]} × {size[1]}",
            "LoRAs (model strength and SHA-256 prefix)", *loras,
            "", "Positive prompt", stage.positive, "", "Negative prompt", stage.negative,
        ])

    parameters = head + "\n" + ", ".join([details, *extra])
    return parameters, (
        f"Prompt enhancer  {enhancer or 'unavailable'}\n\n{base.positive}",
        pass_summary("Pass 1 · Krea 2 Raw", base),
        pass_summary("Pass 2 · Krea 2 Turbo", refiner),
    )


class CivitaiTwoPassSave:
    @classmethod
    def INPUT_TYPES(cls):
        text = ("STRING", {"forceInput": True})
        return {
            "required": {
                "images": ("IMAGE",),
                "base_positive": text,
                "base_negative": text,
                "refiner_positive": text,
                "refiner_negative": text,
                "filename_prefix": ("STRING", {"default": "Civitai/Krea2_demo"}),
                "embed_workflow": ("BOOLEAN", {"default": False}),
            },
            "optional": {"caption_report": text},
            "hidden": {
                "prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO",
                "unique_id": "UNIQUE_ID", "dynprompt": "DYNPROMPT",
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("enhancer", "pass 1", "pass 2", "saved PNG parameters")
    FUNCTION = "save_images"
    OUTPUT_NODE = True
    CATEGORY = "image"

    def save_images(self, images, base_positive, base_negative, refiner_positive, refiner_negative,
                    filename_prefix, embed_workflow, caption_report=None, prompt=None,
                    extra_pnginfo=None, unique_id=None, dynprompt=None):
        saver, fmt = metadata_modules()
        height, width = images.shape[1:3]
        texts = base_positive, base_negative, refiner_positive, refiner_negative
        try:
            parameters, panels = parameters_for_image(
                saver, fmt, unique_id, dynprompt, prompt, (width, height), texts, caption_report,
            )
        except Exception:
            log.exception("Could not trace Civitai metadata for saver %s", unique_id)
            parameters = ""
            panels = ("Civitai metadata unavailable. Check the ComfyUI server log.",) * 3

        writer = saver.SeeSeeCivitaiSaveImage()
        writer._build = lambda *_: parameters
        result = writer.save_images(images, filename_prefix, embed_workflow, prompt,
                                    extra_pnginfo, unique_id, dynprompt)
        files = result["ui"]["images"]
        output_dir = Path(folder_paths.get_output_directory())
        summaries = []
        for entry in files:
            location = Path(entry["subfolder"]) / entry["filename"]
            with Image.open(output_dir / location) as image:
                saved = image.text.get("parameters")
            summaries.append(f"{location.as_posix()}\n\n" + (
                saved or "Saved without Civitai parameters. Check the ComfyUI server log."
            ))
        return {"ui": result["ui"], "result": (*panels, "\n\n".join(summaries))}


NODE_CLASS_MAPPINGS = {"CivitaiTwoPassSave": CivitaiTwoPassSave}
NODE_DISPLAY_NAME_MAPPINGS = {"CivitaiTwoPassSave": "Save Two-Pass Image (Civitai Metadata)"}
