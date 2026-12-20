# Manas Children's Book: Project Plan

**Goal:** an illustrated picture book about the cousins' summers (and winters) at Manas, based on what really happens there. A matching coloring-book edition comes after it.

## Phases

| # | Phase | What happens | Who | Output |
|---|---|---|---|---|
| 0 | **Questionnaire + photos** | You answer `QUESTIONNAIRE.md` and send photos of kids, the aunt, ponies, dogs, the farm | You | Answers + a photo folder |
| 1 | **Story bible** | Character profiles, farm map, list of real routines and words, the story's goal and refrain | Claude drafts, you correct | `story-bible.md` |
| 2 | **Style test** | The same scene (a cousin grooming a pony, a collie watching) drawn in 2–3 styles | Claude generates, you pick | Style decision |
| 3 | **Character sheets** | One sheet per kid, aunt, pony and dog: front, side, 3 expressions, fixed colors and markings | Claude + your approval | Locked character sheets |
| 4 | **Manuscript** | About 12–14 spreads of text, read aloud and revised | Claude drafts, you edit | `manuscript.md` |
| 5 | **Storyboard** | A rough thumbnail for each spread, with text placement and page-turn hooks | Claude | `storyboard` page to review |
| 6 | **Final illustrations** | All spreads in the locked style, plus touch-ups | Claude + tools | Print-resolution images |
| 7 | **Layout + print PDF** | Cover, front matter, bleed, fonts, print-ready PDF | Claude | `book.pdf` |
| 8 | **Coloring edition** | Line art from every spread plus 10–15 extra simple pages, single-sided | Claude | `coloring-book.pdf` |
| 9 | **Print** | A proof copy first, then the run | You order | Books |

## Decisions already made (Claude's calls; change any of them)
- **Format:** 32-page square picture book, 8.5×8.5", with about 12–14 story spreads. The coloring book is 8.5×11", single-sided.
- **Story shape:** vignettes of real Manas life (lessons, chores, hacks, cows, chickens, collies), held together by **one goal across the summer**, a **repeated refrain** from the aunt, and **a collie to spot on every page**. It ends with "see you in winter" as a sequel hook.
- **Privacy:** photos of the children stay out of any public place. Characters are drawn from approved cartoon sheets.
- **Tooling:** start with a hosted image model and reference images for the style test, because it's quick and needs no setup. If characters drift, move to the open-source route (ComfyUI + a LoRA for each character, see `research/open-source-toolchain.md`).

## Character style options (pick in phase 2)
See `research/styles-structure-printing.md` §1. My shortlist:
1. **Countryside ink-and-wash.** Real ponies and tack that horsey kids recognize, a warm nostalgic feel, and the ink layer turns straight into the coloring book.
2. **Chunky big-head cute.** The most charming for ages 2–6, the easiest to keep consistent, and the best coloring pages.
3. **Soft watercolor storybook.** The prettiest gift book, but the coloring edition needs the most rework.

## Story seeds (pick or mix in phase 1)
1. **"Can I canter by the end of summer?"** The youngest cousin's goal runs through lessons, chores and hacks, and pays off on the last hack.
2. **The end-of-summer gymkhana.** All the cousins practice for a family show (egg-and-spoon, grooming prize), and everyone wins something unexpected.
3. **Where's the chicken?** A runaway hen gives a tour of the whole farm, and the collies help find her sitting on eggs.
4. **Waiting for the foal.** A summer countdown ending with a foal born at dawn, and the kids name it.
5. **Summer hooves, winter hooves.** The same routines in two seasons, side by side.
