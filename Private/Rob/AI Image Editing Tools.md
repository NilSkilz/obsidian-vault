# AI image editing for rope/kink photos

Logged 29 Nov 2026, from a question about editing a shibari photo (background/lighting work, a "halo shot").

## What doesn't work

Mainstream AI image editors (Gemini, ChatGPT, Adobe Firefly) all refuse rope-on-skin content; Firefly's filter is twitchy enough to flag bare shoulders.

## What works, by job type

- **Cutouts/backgrounds (no AI content filter involved):** Photopea (free, browser-based, Photoshop-style UI). One-click background removal, then manual layering/grading. This covers most simple jobs (drop in black, add a glow) and needs no GPU. Rob's pick for the 29 Nov job.
- **"Describe the edit" generative work:** needs a local/private pipeline since nothing hosted will touch it reliably. Krita + AI Diffusion plugin (free, Stable Diffusion/Flux built in, inpainting/extending/restyling) or ComfyUI + Flux Kontext dev (open model, text-described edits). Needs a decent GPU, ideally 12GB+ for Kontext.
- **One-off without buying hardware:** rent a GPU (RunPod or Vast.ai), run ComfyUI + Flux Kontext on a 24GB card for ~30-50p/hour. Private, no filter, no terms about uploads, delete the instance after. One-click template, ~15 min setup the first time. Jarvis can write the step-by-step when wanted.

## Hosted NSFW generators: declined

Checked and ruled out as an option for anything identifiable of a partner. The market shifted hard against this over the past year: Civitai banned real-people and kink content (payment processor + deepfake law pressure), Tensor.Art went fully SFW, SeaArt's NSFW side needs unconfirmed verification. What's left skews toward deepfake/"undress" sites, which is a worse privacy trade than the mainstream filters, not a solution.

## Standing idea

If this keeps coming up, a used 3060 12GB (~£210, see GPU market notes) would let Jarvis run Krita/ComfyUI locally and do these edits in-house from a photo + a sentence, rather than renting. Not yet decided, just the fallback if the RunPod route gets used more than once or twice.
