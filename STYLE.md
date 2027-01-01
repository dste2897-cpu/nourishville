# NourishVille art direction

The owner's style guide (December 2026). Follow it for every screen, asset, icon and image prompt. Original designs only: never copy another game's characters, art, logos or names.

## 1. Core look
- **Tone:** high-energy, very polished casual mobile game. Modern isometric board builder meets 3D toy box.
- **Vibe:** optimistic, wealthy, playful, kinetic, tactile. A hand-crafted miniature toy diorama come to life.
- **Two kinds of art:** chunky stylized 3D for places and objects; expressive comic-style 2D for cards, stickers, badges and pop-up avatars.

## 2. Color and light
- Hyper-saturated, high-contrast jewel tones. No muddy grays, dull browns or gritty realism. Shadows are tinted blue, purple or warm magenta, never black.
- Accents: emerald green, royal blue, vibrant coral, warm gold, crisp ivory.
- Bright and sunny, three lights: warm golden-hour key with soft shadows; crisp cool rim (cyan or soft white) on characters and buildings; soft, pronounced contact shadows where things meet the ground.

## 3. Materials
- Smooth semi-matte clay and vinyl, with glossy candy highlights.
- Hand-painted textures, no photo noise. Wood, brick and leaves are chunky, readable shapes with gentle gradients.
- Gold and brass shine like polished toy metal. Glass and water have bright gradients and crisp white shine streaks.

## 4. Buildings
- Raised three-quarter isometric view with a slight miniature (tilt-shift) feel.
- Whimsical, exaggerated, slightly top-heavy: subtle curves, tapered roofs, oversized doorways, chunky trim. Every edge beveled or rounded.
- Charming clutter: giant potted plants, striped awnings, tiny benches, lampposts, cobblestones, round bushes.
- Upgrades must read at a glance: from simple and charming to multi-tiered, ornate and gold-trimmed, with lush planting and celebration.

## 5. Characters
Vinyl-toy bodies with simple newspaper-comic faces. No glossy film-style eyes, no anime anatomy.
- **Proportions:** 2.5 to 3 heads tall. Pill or pear-shaped body, stubby tapered legs, small round shoes. The head with its hat or hair is nearly 40% of the height, and the hat or hair makes the outline.
- **Hands:** short arms that widen toward puffy four-fingered hands, often white gloves or thick cuffs.
- **Eyes:** small solid dark ovals with one tiny highlight, set close together, or a happy arch. No irises or lashes.
- **Nose and cheeks:** round button nose, rosy nose tip and cheeks. Keep the tint soft on darker skin.
- **Hair and mustaches:** big sculpted clouds with smooth grooves, never strands.
- **Mouths:** hidden by a mustache, a small dark-lined grin, or a wide D-shaped laugh.
- **Finish:** soft-touch matte vinyl, no pores or fabric noise. Clothes are thick, simple shells with big buttons and bold color blocks.
- **Stance:** feet apart or mid-hop, like a game token that just landed on its tile.
- **As stickers:** the same proportions with a thick colored outline, flat cel color, round cheeks, white highlight crescents and slapstick poses.
- **Stay original:** never a white mustache, top hat and tuxedo together, or anything else that reads as another game's mascot.
- **Brocci keeps his own approved design:** the owner's flat drawing in `concept/brocci/flat-brocci.html`. Every picture of him is made from it (`node flat.js folder`, then `python3 flat.py folder`), and the 3D Brocci in `app/brocci3d.js` matches it. On screens he moves: `app/broci.js` plays the drawing's own reactions, matched to the moment. Use those reactions rather than inventing new poses. The anatomy model is separate too.

Working models: `concept/gyms/toy.js` (3D) and `concept/gyms/stickers.html` (2D).

## 6. 2D art, icons and interface
- **Stickers and cards:** clean, slightly weighted ink outlines, cel-shaded color, soft airbrushed volume, action lines, sparkles, dramatic foreshortening.
- **Buttons and panels:** juicy 3D look, thick beveled borders, glossy top highlight, soft drop shadow, pill or squircle shapes.
- **Effects:** floating gold coins, confetti, glowing star sparkles, soft motion trails.

## How it fits the app's existing rules
- Text stays easy to read, and color is never the only signal.
- Calm mode and reduced motion still tone all of this down. Nothing flashes.
- Coins are earned, never sold, and celebrations never reward overdoing it.
- The anatomy colors keep their meaning.


---

**Owner decision, December 2026:** purple is not part of the color scheme. Screens use green, cream, gold and warm brown, with coral, teal and sky blue for buildings. Brocci wears yellow-gold overalls. Purple clothes and furniture stay as choices.

**The park, December 2026:** keep it a natural park. A toy-board version (tiles round the track, giant corner toys, a base under the character, a higher camera) was tried and the owner had it removed.
