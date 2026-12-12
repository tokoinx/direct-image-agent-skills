# Direct Image Agent Skills · v0.3.0-alpha.1

[日本語](README_ja.md) · [Offline test results](docs/TEST_RESULTS.md) · [Security](SECURITY.md)

Five experimental skills for building scrolling scenes, web avatars, motion posters, product pages and lighting controls. **Unofficial project for Google Nano Banana 3.** No affiliation, sponsorship or endorsement by Google, EvoLink, Live2D Inc., OpenAI or Anthropic. Third-party terms and notices continue to apply.

> [!WARNING]
> **Experimental alpha. Live Google Cloud image generation and browser interaction have not been verified.** Local tests use synthetic inputs. No production support or commercial performance guarantee.
>
> **Paid requests send prompts and complete images, including metadata, to Google.** Even a timeout may incur charges. Keep `NB3_ALLOW_PAID` unset until you approve the inputs, request count and budget. Start with the [offline dry run](GOOGLE_SETUP.md).

Codex or Claude Code → one skill → Python adapter (Node bridge where needed) → Google Cloud global generateContent → gemini-nano-banana-3. No model fallback. Only generation needs Google credentials. Setup downloads use GitHub and package registries.

| Skill | Intended output | Local check |
|---|---|---|
| direct-parallax | 4K planes and scrolling site | 2 WebPs and HTML |
| direct-web-avatar | WebGL gaze, blink, mouth and hair controls, no Cubism export | rig and HTML |
| direct-motion-poster | 60 fps loop and animated typography | 1 s MP4 and text project |
| direct-product-images | Editable prices and copy, 12 detail and 10 ad images | 22 HTML pages only |
| direct-relighting | Toggle lights, adjust position and color, shadows, reflections, rain, fog and demo | Maps, QA and HTML |

A fresh installation of all dependencies remains unverified. Never enable paid calls in CI.

## Build in a new folder

Target macOS Sonoma on Apple Silicon, Python 3.12, Git 2.43+, Node 24 with npm and FFmpeg 8. Install the tools from their distributors or Homebrew. The optional text workflow requires separately reviewed GSAP 3.14.2 and HyperFrames 0.10.33. uv is optional. Use a trusted environment with the virtual environment active.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install --only-binary=:all: -r requirements.txt
python3 -B -m unittest discover -s tests
python3 -B build.py --out built-skills
python3 -B tests/integration.py built-skills
python3 -B release.py built-skills dist
```

To use verified local inputs append `--source upstream` to build.py. For optional installation append `--install codex` or `--install claude` on a fresh build. Existing names are refused. Alternatively copy individual complete built folders under ~/.agents/skills or ~/.claude/skills only if absent. Source skills are overlays. Keep notices and licenses. In each installed scripts folder with package.json run `npm ci --ignore-scripts`, then `./node_modules/.bin/playwright install chromium` after reviewing downloads. Install dependencies after packaging. Ask the agent “Use direct-parallax to plan a scrolling page from my two licensed images. Show the proposed uploads and cost before any generation.”

The source archive contains build logic, Direct code, instructions, tests, provenance and notices. The skills archive contains five runnable folder layouts, no dependencies. New Direct contributions are licensed under Apache-2.0 to the extent the publisher can grant those rights. Upstream skill terms are Apache-2.0 or MIT. No collection media is licensed here. See [origins](THIRD_PARTY_NOTICES.md), [audit](docs/LICENSE_AUDIT.md) and [release steps](docs/RELEASE_CHECKLIST.md).


## Migration from v0.2

Use a new folder. The five names above replace the earlier commands. Never install over an existing directory. Regenerate lighting plans locally from a reviewed scene.json in a clean folder. Old prompts.json and custom hints are not rewritten. Inspect #direct-licenses on each exported HTML page. The avatar entry point is avatar_pipeline.mjs. Historical references in attribution files are intentional. See [the v0.3 audit](docs/LICENSE_AUDIT.md).
