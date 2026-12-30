# Directing the handoff

[Back to setup](../README.md) · [Watch the example](https://claravale.studio/skills/stickman-story-animation#watch)

## Read the silhouette

On a wide shot, the table separates the figures until the envelope brings them together. The window establishes where Mia is looking. Keep the receiver in profile after the turn. The back of the skull, ear, cheek and far eye need consistent visibility. The ponytail is attached to a moving point on the head, with delayed motion near the tip.

Use the same chest transform for the collar, head, hem and shoulder pivots. In letter.py the near and far anchors are local (−19, 44) and (14, 44). A world-space shoulder should move with the torso. A shoulder sliding across a stationary hoodie signals a bad interpolation. Test both arms even if the far one is mostly hidden.

## Contact sheet at 25 fps

| Frame, zero based | Story action | Check |
|---|---|---|
| 14, 24, 34, 44, 54, 64 | Approach | The foot on the floor stays planted. Alternate the four step sounds. |
| 83 | Grip | The near wrist meets the edge. Keep the elbow below the wrist during extension. |
| 85–104 | Turn | Let head and ponytail settle into the same side view. |
| 149–157 | Shared hold | Both wrists follow the same envelope transform at different edges. |
| 158–173 | Release | Open the fingers and withdraw the giver's arm. Leave the object with Mia. |
| 174–224 | Reaction | Match the envelope across the cut. Use a blink and a small change of expression. |

Use separate tracks for wrist angle, finger curl and object ownership. If a target exceeds the sum of the arm lengths, adjust the stance or object path. Keep elbow bend on one side of the shoulder-to-hand axis. A hidden elbow still needs a stable solution.

## Build the next shot

Copy the project before editing. Start with table(), envelope(), grip() and scene() in scripts/letter.py. Change the silhouette and both grip offsets as a unit. Keep near hands on top of the prop and far fingers behind it. Measure a support foot in world space before camera movement. Revisit the checks whenever the geometry changes.

For a reverse shot, keep screen direction consistent and account for the hand that now owns the prop. Preserve the established light source. For a night reveal, draw luminous details on a transparent full-frame canvas, blur the light only and add it back before the characters. Check the bottom of the glow against the dark wall for a hard crop.

## Listen twice

Start with the voice stem alone. Mark the last consonant of each line, then leave roughly 0.2–0.5 seconds where the next thought follows immediately. Leave more space for a surprise. The 1.08 tempo setting applies once at generation. Review a natural take before increasing it.

Then mute narration. The walk, turn and exchange should still be easy to identify. Vary the four footsteps, pan toward the active side and keep cloth below paper. Align the first transient with contact. For long rooms, build a seamless ambience bed and check loop boundaries in headphones. Listen again in mono. The mixer ducks ambience during speech and applies a soft limiter to the master. Check the exported AAC too.

## Compare two passes

From a working copy, compare two equal nine-second shots with audio in the second file.

~~~bash
python scripts/compare.py first.mp4 revised.mp4 comparison.mp4
ffmpeg -i revised.mp4 -af ebur128=peak=true -f null -
~~~

The comparison uses fixed windows. Change them for a different duration. A human review is still necessary for weight, eye direction, finger overlap and the cause of a reaction.
