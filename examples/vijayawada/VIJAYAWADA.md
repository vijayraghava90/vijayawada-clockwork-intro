# Vijayawada: A City on the Krishna

A 32-second animated atlas study for Blender and FFmpeg. Carved terrain, enamel
water, and moving brass gears form a miniature of Bhavani Island, Prakasam
Barrage, Kanaka Durga Temple atop Indrakeeladri, Kanaka Durga Varadhi, Dr. NTR University of Health Sciences, and V.R. Siddhartha Engineering College. Layout, timing and architecture
are intentionally stylized, not a survey or scale model.

From this directory, with Blender 4.3+, NumPy and FFmpeg installed:

```sh
blender -b --python-exit-code 2 --python vijayawada_scene.py -- ./output --render
python3 vijayawada_finish.py ./output /absolute/path/to/a/serif-font.ttf
```

The first command saves an editable `Vijayawada.blend` and renders 570 PNG
frames at 18 fps. The second synthesizes a stereo score and adds titles,
producing `Vijayawada-Clockwork-Intro.mp4`. No third-party recording is used.

**References:** [Incredible India: Bhavani Island](https://www.incredibleindia.gov.in/en/andhra-pradesh/machilipatnam/bhavani-island)
and [Government of Andhra Pradesh: Kanaka Durga Temple and Prakasam Barrage](https://krishna.ap.gov.in/top-tourist-places/).
[JICA: Kanaka Durgamma Varadhi](https://openjicareport.jica.go.jp/pdf/1000047976_02.pdf#page=7),
[Dr. NTR UHS](https://drntr.uhsap.in/index/Contactus), and
[Siddhartha Academy](https://siddhartha.edu.in/contact-us/) informed the additional stops.
The annular gear mesh profile is adapted from Sai Subhash Yeniganti’s original
MIT-licensed `template.py`; its attribution and license remain in this fork.
