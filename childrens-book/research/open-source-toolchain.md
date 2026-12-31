# Research: open-source toolchain

_Compiled 2026-12-20. Stars and activity came from a GitHub mirror. Check each license on the repo before you publish._

## Consistent characters
| Project | Stars | License | Status | Use |
|---|---|---|---|---|
| [ostris/ai-toolkit](https://github.com/ostris/ai-toolkit) | ~12.9k | MIT | very active | Train one LoRA per character (cousins, aunt, ponies, collies) on approved cartoon character sheets. The most reliable way to keep both kids and animals consistent |
| [bmaltais/kohya_ss](https://github.com/bmaltais/kohya_ss) | ~12.7k | Apache-2.0 | active | Alternative LoRA trainer with a GUI (SDXL) |
| [cubiq/ComfyUI_IPAdapter_plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus) | ~6.2k | GPL-3.0 (IP-Adapter itself is Apache-2.0) | maintenance only | Reference-image style and character with no training step. Works on animals, good for drafts |
| InstantID / PhotoMaker / PuLID | 3.6k–12k | code Apache, **face models are non-commercial** | mostly dormant | Human faces only and weak cartoon likeness. Use for exploration only |
| [QwenLM/Qwen-Image](https://github.com/QwenLM/Qwen-Image) (+ Image-Edit-2511) | ~8.5k | Apache-2.0 | active | Good reference-based editing and photo-to-cartoon, and allowed for commercial use |

## Pipelines
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI): ~152k stars, GPL-3.0. In practice this *is* the pipeline: one saved workflow (LoRAs + pose ControlNet + scene prompt) re-run for each page.
- [krita-ai-diffusion](https://github.com/Acly/krita-ai-diffusion): ~11k stars. Paint over results, fix hands and inpaint inside Krita.
- [StoryDiffusion](https://github.com/HVision-NKU/StoryDiffusion): ~6.5k stars, Apache-2.0, dormant since 2024. A research demo only.
- There's no mature open-source "AI children's book" repo.

## Coloring-book line art
- [comfyui_controlnet_aux](https://github.com/Fannovel16/comfyui_controlnet_aux) (Apache-2.0): lineart, anime-lineart, TEED and HED preprocessors.
- [Anime2Sketch](https://github.com/Mukosame/Anime2Sketch) (MIT): turns a cartoon into a sketch in one step.
- [informative-drawings](https://github.com/carolineec/informative-drawings) (MIT): turns a photo into a line drawing, for "real farm" bonus pages.
- [MistoLine](https://github.com/TheMistoAI/MistoLine): SDXL lineart ControlNet.

## Layout and print
- [Scribus](https://github.com/scribusproject/scribus): GUI layout, CMYK, PDF/X-1a, bleed.
- [Typst](https://github.com/typst/typst): text-based templates, which makes it easy for an assistant to write. Limited CMYK, so convert with Ghostscript.
- [WeasyPrint](https://github.com/Kozea/WeasyPrint) / [Paged.js](https://github.com/pagedjs/pagedjs): HTML/CSS to print PDF.

## Vectorizing and upscaling
- [vtracer](https://github.com/visioncortex/vtracer) (MIT) and Potrace/Inkscape: trace line art to vectors.
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (BSD-3) and [Upscayl](https://github.com/upscayl/upscayl) (desktop app): upscale to 300 dpi.

## Licensing gotchas (if the book is sold)
- **FLUX.1-dev and FLUX.2-dev are non-commercial.** FLUX.1-schnell and FLUX.2-klein-4B are Apache-2.0.
- **InsightFace antelopev2 is non-commercial.** InstantID, PuLID, IP-Adapter-FaceID and PhotoMaker V2 all depend on it.
- **Safe bases:** Qwen-Image (Apache-2.0) and SDXL (OpenRAIL++).
- Purely AI-generated images may not be copyrightable. Human edits, the text and the layout help establish authorship.
- Real children: get parental consent, keep photos private, and train on *drawn* character sheets, not raw photos.
- KDP asks you to declare AI-generated content.

## Recommended minimal toolchain
1. ComfyUI + Qwen-Image / Qwen-Image-Edit (or SDXL): character sheets and pages. GPU with 12–24 GB, or a rented one.
2. ai-toolkit: one LoRA per character. GPU with about 24 GB, about 1 hour per character.
3. controlnet_aux lineart + vtracer/Potrace: the coloring edition.
4. Upscayl: print resolution.
5. Krita + krita-ai-diffusion: hand touch-ups.
6. Typst or Scribus: layout and the print PDF. CPU only.

**Simpler alternative with no GPU:** a hosted image model (e.g. ChatGPT/GPT-image, Midjourney, or the ElevenLabs image tool connected to this session) with reference images, plus the same layout step. It's faster to start, but character drift is harder to control across 14 spreads.
