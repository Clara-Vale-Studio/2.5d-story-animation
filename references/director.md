# Directing the handoff

[Back to setup](../README.md) · [Watch the example](https://claravale.studio/skills/2.5d-story-animation#watch)

## Read the silhouette

On a wide shot, the table separates the figures until the envelope brings them together. The window establishes where Mia is looking. Keep the receiver in profile after the turn. Keep the skull round. Omit detached ears in this design. Let cheek, fringe, eyes and mouth describe the change of angle. The ponytail is attached to a moving point on the head, with delayed motion near the tip.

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

## Acting with hands, eyes and mouth

Use the same finger count through a shot. In scripts/act.py the default is a thumb and three fingers. The optional close=True variant adds a fourth finger. Choose once for the character. The wrist is the origin and angle is in radians. A relaxed hand can start at curl=.36. Use curl=0 for a reach, curl=1 for a fist, point=1 with curl=0 for a pointing gesture. Turn the wrist with the forearm. Use turn from +1 (palm) through 0 (edge) to −1 (back), and side=-1 to mirror.

For thin props, draw paper_grip(wrist,side,amount,front=False), then the paper, then paper_grip(wrist,side,amount). Use side=-1 on the left edge. Move both passes with the prop until release. For a horizontal lever use lever_grip(q,fist,folds). Supply a function q(u,v) that maps local handle coordinates to the shot. The example scale assumes a bar about 18 units high and a wrist at (−28,1). Ramp fist down from 1 after knocking. Close three fingers over about .23 seconds, delaying each by .02 seconds. Start lever rotation after contact, rotate q with the bar, then relax the digits before pulling the wrist away. The returned triples are root, middle and tip coordinates for each finger. This is a drawn contact pose. The scene supplies wrist placement, arm IK and depth order.

For eye acting use expression.eye with gaze in [−1,1], blink in [0,1], signed brow tilt and lash direction. Raise the inner brows for concern. Lead a head turn with the gaze. Hold a surprised round mouth briefly before breaking into a smile. Check the far eye at three-quarter view.

For dialogue time the mouth against the recorded take. For example, with letter imported as l and expression as fx, this line uses an illustrative call to Mia. Set t to seconds from the start of the shot and call this while act.d targets the live 2x drawing layer.

```python
call = [(0, 'M'), (.10, 'E'), (.21, 'A'), (.34, 'ask')]
l.head(600, 310, .1, False, l.blink_at(t, .9), 0, 0,
       brow=5, speech=(t - .4, call))
```

The first and last poses hold outside the keyed range. Add a rest key at either end as needed. Use M for closed lips, E for a wide vowel, A for open, O and U for rounded, S for teeth, F for lower lip contact, D and R for transitions. INTRO and CALL in expression.py are hand-timed examples for particular takes. Retime for each new recording. Leave speech unset during voice-over. For a separate profile layer call sister_head with custom_eye=True and draw both eye and mouth before rotating the layer.


### Rounded lids and turns

Keep the upper lid as one round cap. Its endpoints meet the pupil with a small overhang. Compress the lid, pupil and highlights together during a blink. The brow moves independently. Keep both eyes visible at three-quarter view and progressively narrow the distant eye at profile.

For a turn to camera right, lead with the gaze by about three frames at 25 fps. Ease face from 0 to .87, then let the chest follow by about four frames with both shoulders in chest space. Move the hairline with the face. Keep the head outline continuous. Do not pop an oval ear into frame at a yaw threshold. For Mia's turn from a back view, pass a single smooth turn fraction to sister_head. Inspect the cheek and fringe throughout the turn, especially at 25%, 50% and 75%. The ponytail follows a beat later.
