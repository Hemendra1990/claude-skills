# Faults the user sent back (and the fix)

Every row is something the user actually rejected, mostly on shorts that already scored 22/24 and passed the motion
gate. Check your frames against all of it at step 5. Quotes are the user's words.

## Characters
| Rejected | Fix |
|---|---|
| Bean-head / ellipse-and-capsule characters: "very bad" | Ramu Kaka ToonStudio 2D look, bezier silhouettes, cel shading, glossy eyes |
| Realistic MPFB humans talking in film close-ups: "teeth are looking like monster teeth", "not properly rigged" | Films: VRoid anime cast (anime-3d-film). Narrated zackd shorts may keep MPFB (approved 3 times) with no open-mouth close-ups |
| 3D clay Blender cast + indoor shots: "Don't use 3D characters ... Indoor shots dont look good" | 2D cast as cards in an open, colourful, crowded outdoor 3D world (Howrah recipe) |
| King with pearls pasted across his chin: "Ornament on his face" | Build ornaments into the drawing, never paste over a sprite |
| Crowns on casual sprites, a hard hat on a king: "characters are not matched with the Video" | Costume fits the story and period |
| "their neck is not connected" | Zoom every head and neck at 1:1 before showing a sheet |
| Same lead face in many shorts: "has been repeated multiple videos" | New faces per short; extras unique per shot on screen |
| White kurtas, white sarees, beige uniforms | Saturated colour on every garment, coloured borders on uniforms |
| Beard or moustache drifting off the head | Key facial hair to the head, check bearded faces in motion |
| Held props hiding hands | Draw props held across a body after the head so hands show |
| One still card per character | Per-action alpha sequences (walk, point, talk, laugh, shrug, wave); feet on floor by drawn pixels |

## Explaining and showing
| Rejected | Fix |
|---|---|
| Diagram bubble over a face, bar-chart card: "it feels like a sticker, you must use scenes" | Cutaway, real props or a staged comparison inside the 3D world |
| Generic shot under a vivid line ("14,000 men" with a few people) | Drone shot of a real crowd; every key word gets its own literal picture |
| "every day and night" with no light change | Time-lapse sun/moon light |
| "London to Constantinople" with a blurred sky; "Landed from TamilNadu" without a map | Travel sequence: map of the region + vehicle on the route |
| "Giant thorn hedge" made of green blobs | Hero object built to look like its name, dramatic low-angle reveal |
| One woman held for 4 s through a long line: "being shown more than one second" | About 1-1.5 s per face; cut across characters and angles |
| Line says "morning", scene at night | Light matches the line |
| Cartoon blob fire: "use the actual fire" | Real or realistic animated flames |
| Solid "mushroom" water jet | Liquids fan out with droplets and foam |
| Heavy lens blur: "not clearly visible" | Keep hero action sharp, small blur only |
| Fresnel/wireframe "ghost" comparison object read as a shadow | Full-colour see-through copy |

## World and assets
| Rejected | Fix |
|---|---|
| Box train, plane with detached engines, slab boat, grey box birds | Modelled assets: BlenderKit (Mac only), Poly Haven, Quaternius, Meshy, our GLB kits |
| Blob trees, floating moss cards: "trees and buildings doesn't look good" | Real tree assets; check foliage edges at full size from the highest aerial |
| Flat field drone shot: "looks as a patch" | Mountains, trees and depth; shoot it cinematically |
| Track strip that "feels halfway cut" | Extend set pieces past every frame edge the camera sees |
| Procedural Konark: "this doesn't look like Konark sun temple" | Named monuments from Meshy multi-image of a 4-view reference |
| BlenderKit elephant: "Poor Elephant render", wrong legs | Meshy model rigged by our Blender script; columnar legs, hind knee forward |
| 2D cobra puppet: "use the 3d model we already have" | Reuse rigged GLBs on disk first (`elephants-bees/public/sanchi/cobra.glb`, `stories/*/meshy/`) |
| Few palms for "jungle" | Hundreds of instanced trees, drone flight over the canopy |
| Big 3D animal face close-up at the opening | Aerial of the group; no big face close-ups of 3D animals |
| Sparse, empty backgrounds | 6+ moving extras in wide/medium shots, 2+ behind close-ups, dense dressing near/mid/far |
| Dark frames | Mean brightness about 0.58 or more; light the scene |

## Staging and physics
| Rejected | Fix |
|---|---|
| Man in a coach doorway in mid-air: "is hanging, clearly specifies AI slop" | Feet on a visible floor or step in every pose |
| People sunk into a stage | Read the real top height of raised surfaces from the model |
| "snake inside table"; train passing through people ("glitch") | Intersection and card-plane checks every frame, counts must be 0 |
| Queen standing in front of the wall: "Queen is outside of the Window" | Person behind the sill, card plane behind the window plane |
| Floating palanquin: "should be carried by 4 people" | Every carried or pulled thing has carriers or animals |
| Wrong peacock / elephant anatomy | Real silhouette and gait |
| Card close-up inside a primitive 3D cab | Frame characters through the window from outside |
| RGB-tear whip smear, 1-frame stale cast pop | Remove the whip effect on HDR buffers; check transitions frame by frame |

## Camera and opening
| Rejected | Fix |
|---|---|
| Sydney opening travelled from frame 0 and lost 41 % at once (Howrah held one shot, lost 20 %) | Face at frame 0, hold one composition to about 2 s, nothing across the lens |
| Hawa Mahal opened on the queens' close-up | Place shorts open on the place from the air, then dive to the characters |
| Yawn short opened on a person: "first show the Mandap ... in aerial or drone view" | Event venues open place-first too |
| "Station master Pandey ..." shown without the station | Narrator names a person: show the place first, then bring the camera to him |
| Glide-and-hold camera: "our camera moves but doesn't follows" | Follow camera rides a mover into each new place (after the first 2 s) |
| "feels like Static images" (Moon v1) | Motion gate; every actor moves each beat, extras animate, no long dips |
| "camera angles are poorly used" | Drone, low, high, over the shoulder, dolly, crane |
| "less closeup shots instead wide shots with environments ... colorful objects and characters" (Hapus mango, 2026-12-03) | Wide by default: full bodies, character <= 35 % of frame height, named object big in the world (<= 45 %), about 5 close-ups per short at most, <= 1.2 s |

## Sound and voice
| Rejected | Fix |
|---|---|
| Music bed at reference level (19-21 LU under): "Add bgm" | A real tune about 12 LU under the voice |
| Synth train SFX; then real SFX too quiet: "can we increase the volume" | Real recorded Pixabay SFX, vehicle beds about 7 LU under the voice |
| "robotic" narration | Punctuation (! ...) in the script, continuous delivery, gentle leveller |
| Slow dialogue (2.56 words/s in a film) | Voice reel at normal and 1.15 speed at the cast gate; let the user pick |
| Repeated shouted name run together ("Dasarath, Dasarath") | Insert about 0.5 s between repeated calls |
| Hindi voice Twinkle, Maya | Hindi narration = Deepak `6c838cac` at 0.85 |
| Claude's pitch-based voice picks | User picks every role by ear (A/B) |

## Process
| Rejected | Fix |
|---|---|
| Calling a short "the best yet" from thumbnails | Look at full-size frames, first and last especially |
| Self-scored "better than the reference" | Blind panels only (`blind_panel.py`, eight reviewers); report totals even when we lose |
| Long render, then finding a box train and flapping mouths | Automatic checks + stills + a short reel to the user before any long render (films) |
| Reviewers that took hours | One review per stage, blockers only, about 15 minutes |

## Generated video and the "slideshow" look (2026-11-23, Trincomalee long film)
| Rejected | Fix |
|---|---|
| Archive stills with zoom-only moves ("slideshow, not a movie") | Every line shows the event happening; nothing held over 2 s without real activity |
| A film planned around Google Flow clips: "I don't want people to feel that it is entirely AI-generated ... I don't want the tag AI Content" | Build every picture yourself (three.js or Blender, real depth). Flow costs at most 300 credits per film and is only for a few inserts. Never use a Flow clip in the opening |
| Rigged 3D characters with broken poses | Rigged 2D cast in a lit 3D world, or MPFB people never held in close-up; check every pose at full size |
| A deathbed scene with the man standing behind an empty bed | Check a labelled mid-frame of every shot against its narration line, for story logic, not just looks |

## Hands holding props (2026-11-26, England batch: Blood heist + Pepys casts)
| Rejected | Fix |
|---|---|
| "Hand gesture is not correct ... Paper holding is incorrect ... weight is not correct": pikes and oars beside open hands, parchment floating in front of the fingers, crown on bent-back fingers, cuffs/rosettes/heels floating | Pose the arm first, then solve the hand ON the prop and attach it with Child Of (inverse from the evaluated pose). Re-solve after every pose change. Weight every trim or tie it to the right bone |
| Grips "checked" by fingertip distance only: flat palms on a pole and an open handshake hand round a pistol passed | Also measure each finger's wrap round the shaft (fist >= 200 deg) and judge the SIDE close-up by eye. One review sheet per holding character: body front/side/top + each hand front/side/top/bottom; the coordinator opens every one |
| Cloth draped over a held prop (crown under a gown) read as a stiff box; a standing two-person faint read as odd | Show the prop openly; re-stage hard contacts as one simple contact (seated faint, palm on shoulder) |
Method + kit: memory `finger-grip-method.md`, code `~/england-shorts/kits/lib/grips.py`, `stuart.py` (hold_upright, hold_bail,
hold_flat, cup_side, pinch_sheet), `kits/sheets/review.py`.
