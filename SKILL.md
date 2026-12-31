---
name: 2-5d-story-animation
description: Animate 2.5D stories with layered 2D cartoon characters, expressive faces, grounded walks, turns, hand-to-prop contact, English narration, Foley and ambience. Use for character-led story shorts, cartoon acting, prop exchanges and sound-timed scenes. Includes a runnable landscape handoff and optional Blender Rigify motion editing.
---

# 2.5D Story Animation

Use the installed folder as a read-only template. Work in a new project folder with copies of scripts, assets, examples, lines.json and cues.json. Preserve the user's original projects and previous cuts. Read README.md for setup and references/director.md for motion, staging and sound decisions. Work locally. Publishing is a separate action.

## Plan from the action

1. Write a beat sheet with time, framing, gaze, action, owner of each prop, spoken line and sound cue. Use English narration by default. Prefer short lines and measured pauses. Block a reaction before changing shots.
2. Confirm the requested frame shape. For 16:9, put the two sight lines on opposing thirds with a usable contact zone between them. Recompose a vertical brief around depth and over-the-shoulder detail. Never stretch a completed clip.
3. Start with one demanding exchange. Use scripts/letter.py as the working scene and scripts/act.py for drawing. Replace staging, acting and cues for the new story. The bundled script plays a specific nine-second sequence. A changed prompt alone does not change its choreography.
4. Use scripts/mocap.py and scripts/joints.py for the walk and the turn. Keep shoulder anchors in chest space and feet fixed during support. Blend joint angles into reach, then constrain the wrist to the prop. Give the far hand a resting position. Lead a turn with the eyes, then head and chest. Keep a continuous round upper lid and an earless contour. Narrow the far eye gradually. Let hair follow. Inspect the hands before, during and after release.
   - Use the acting guide in references/director.md. Keep the palm silhouette continuous and thumb opposed. Split paper_grip around the paper layer. Bind lever_grip to a moving handle. Use expression.eye for gaze, blink and brow changes. For on-screen speakers key the speech track to the actual vowels and lip closures. Keep narration separate. Review finger spacing and eye direction at shot size and in close-up.
5. Use the recorded WAVs for the demo. For new dialogue, accept supplied WAVs or generate new takes with scripts/voice.py and an authorized reference if needed. Keep private samples outside the distributable folder. Measure the files before setting cue times. Do not recycle a previous line under a new transcript.
6. Time steps at shoe contact and paper on contact or bending. Put continuous room sound beneath the cut. Render stems with scripts/mix.py. Reject clipped words, accidental overlaps and cues outside the scene.
7. Run scripts/check.py on the bundled shot. When changing timing, update the frame ranges and contacts in a project-local test. Preview the approach, release and reaction at full speed and half speed. Check a decoded MP4 for duration, frame count, audio and seams. Return the film, editable files and any remaining limitations.

For a longer film, persist a cast sheet, layout and prop state across shots. Render shots separately and align the final edit against a single dialogue timeline. Check an entire scene before scaling up. The included motion tests cover the example, not arbitrary new choreography.
