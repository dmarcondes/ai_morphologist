# PROBLEM

**Images.** Frames taken from a small drone flying over a test field where inert landmines lie on the ground. A visible camera (`rgb`) and a long-wave thermal infrared camera (`lwir`, 8–14 µm) look down together. Each frame has the two images of the same instant, registered to each other, with metadata `rows`, `cols`, `month`, `time_of_day` (`morning`, `noon`, `afternoon`). Both are uint8 arrays of shape (512, 640, 3), decoded from JPEG. `lwir` is the thermal camera's display image, not a measurement of temperature: the camera scales each frame to its own range, and renders it either in grey or in a colour palette (from black through purple, red and yellow to white) that maps the same scaled values to colours. The drone's height is not given.

**Targets.** People drew a box around every mine they saw in each frame, on the images; a second person checked one frame in ten. In `frame_target.npz`:

- `boxes`: one row `[y0, x0, y1, x1]` per mine, in pixels of the frame;
- `classes`: the class of each mine: `ap_plastic`, `ap_metal` (anti-personnel), `at_plastic`, `at_metal` (anti-tank).

**What the targets are.**

- The mines are where the field's organisers put them, so a mine is there whether or not the image shows it; the boxes are where the annotators saw one. They are what is sought, and what your errors are counted on.
- The boxes were drawn by hand: they are larger or smaller than the mine by a few pixels, and a mine that the annotators could not see in a frame may have no box. A mine your operator does not find is for your model to explain.

**The phenomenon.**

- *The field.* One test site, in Kansas, on grass (green in May, dry in January) with patches of bare soil, with 21 types of landmine laid on the surface: anti-personnel mines, from a few centimetres to about fifteen across, and anti-tank mines, about thirty centimetres across, with metal or plastic bodies. The mines are inert (no explosive), with the shape and materials of real ones. The drone flew over the field at 5, 10, 15 and 20 m, in May and in January, in the morning, at noon and in the afternoon. The frames of one flight show the same mines from other heights and positions, so one mine is seen in many frames.
- *How the thermal image forms.* A thermal camera measures the radiation the ground emits, which grows with its temperature and its emissivity, plus the sky's radiation that the ground reflects. A mine and the soil around it heat in the sun and cool at night at different rates: they differ in heat capacity, conductivity and emissivity, and a mine on the surface is not coupled to the ground as the soil is. So a mine appears warmer or colder than its surroundings, by an amount and with a sign that change with the time of day, the season, the weather and the soil's moisture; twice a day the two pass through the same temperature and the contrast vanishes. Metal reflects the cold sky and can appear cold; plastic emits nearly as soil does. Grass, stones, holes, bare patches and shadows make their own thermal pattern. The camera is an uncooled sensor of low resolution, with noise, blur, vignetting and a gain that it sets for each frame.
- *How the visible image forms.* In visible light a mine is seen by its shape (discs, cylinders, boxes, the wings of scatterable mines), its colour (mostly olive, green, sand or black, made to blend with the ground) and the shadow it casts; grass can hide it in part.
- *Scale.* The size of a mine in pixels falls in proportion to the drone's height: at 20 m the smallest anti-personnel mines span only a few thermal pixels.

**Literature.** Search the web for the phenomenon, not for methods: the thermal signatures of surface-laid landmines and how they change over the day and the seasons, the thermal physics of soil and vegetation, the shape, size and materials of common anti-personnel and anti-tank mines, and how uncooled thermal cameras form an image.

**Task.** An operator `operators/final/operator.py` with a function `run(unit)` that receives one frame (its two images and their metadata) and returns for it (in the form of `tools/README.md`):

- `mines`: one row `[y, x, score]` per mine found, in pixels of the frame; the score says how sure you are that a mine is there, on the same scale on every frame;
- `threshold`: the rows with a score at or above it are your answer.

**The goal.**

- Find every mine in each frame, and no false one, as your model of the images says a mine appears. Where a mine is not found, say why the images do not show it.
- At your threshold, reach zero error on the test set.

**What is an error** (on the test set, at your threshold). A target mine is found if one of your answer's points lies inside its box or within 2 pixels of it. Each target can be found by only one answer point, and each answer point can find only one target; when several could find the same target, the one with the highest score gets it. The errors, counted over all frames:

1. anti-personnel mines not found;
2. anti-tank mines not found;
3. answer points that found no mine.

**Data.**

- 217 frames from the January flights (morning, noon and afternoon), with their targets (1,763 boxes: 399 anti-personnel, 1,364 anti-tank), are yours (`data/`). The form of an operator and the libraries are in `tools/README.md`.
- 880 frames from the May flights (235 in the morning, 354 at noon, 291 in the afternoon) are the sealed test set; no May frame is yours. Your final operator is run on them once, after you finish, and its errors are counted.

**Means.** You can start other agents, which use Opus 5.5.

**Computation.**

- The machine has 12 cores and 15 GB of RAM; everything the lab runs, its agents included, shares at most 13 GB of it.
- The final operator must process one frame in at most 1 minute, in a single process, with at most 4 GB of memory. A frame that takes longer or more memory counts as an empty answer: no mine found.

**Blocked:** any public copy of this dataset or of its annotations.
