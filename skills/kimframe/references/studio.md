# Run a film production

Work through the following responsibilities as one coordinated crew. Keep one film.json, one set of character IDs and one timeline for each edition. An agent can perform several roles. Describe the work actually done without implying that people or other agents participated.

## After the ten creative answers

1. **Producer and writer.** Translate the brief into a title, one-sentence story and visible turning point. Write the complete screenplay, including place, time, playable action, pauses and dialogue if any. Read it against the target duration. Give a silent film physical action instead of invented narration.
2. **Director.** Choose the audience viewpoint, the first image that invites a question, the change and the closing image that answers it. Give each shot a purpose and each performer an objective and obstacle. Make a separate shot breakdown with planned timing and sound cues. Remove redundant coverage.
3. **Production designer and costume.** Define cast proportions, turnarounds, expression changes, wardrobe, hero props, set landmarks, scale, entrance paths and light sources. Map positions to the shared world. Follow art-direction.md for the exact visual sheet list. Skip human sheets only for a film without people or characters. Give abstract subjects their own design studies.
4. **Storyboard artist and cinematographer.** Produce a real panel per shot. Include camera height, angle, composition, direction of travel, motivated movement, lens or vertical field of view and key light. Match board framing to the planned aspect. Check the axis, eye lines and silhouettes across panels.
5. **3D layout and camera.** Animate world objects, camera and light in project data for the C++ renderer. Run plan, complete the visual assets, then run previs with --art-from. Inspect the first, middle and last frame of every shot and the full preview. Show the scene data, camera trajectories and source. Describe any difference between the designed performance and proxy geometry.
6. **Editor, sound and continuity.** Watch every cut, compare the frames around it, and check prop hands, wardrobe, directions, action matches and reaction holds. Check the expected final frame count. Mark sound intentions separately from actual recordings. Use measured accents only with authorized audio. Report the checks and limitations by shot. Fix continuity failures in a new edition before presenting it.

## Production fields

Add these fields to the project before running plan. This fragment illustrates structure only. Use original content in the project's language. A scene can span several shots. Write the action of each shot once in its screenplay passage. Use the shorter action field for blocking.

```json
{
  "production": {
    "title": "Last Ferry",
    "logline": "A keeper relights the beacon when a small boat turns back.",
    "intention": "Let the audience discover the boat through the keeper's change of gaze."
  },
  "shots": [
    {
      "heading": "INT. LIGHTHOUSE — DUSK",
      "screenplay": "A thumb hovers over the switch. A distant horn. The keeper leans closer to the glass and pushes the switch home.",
      "lighting": "A cold window edge gives way to the rotating amber lamp."
    }
  ]
}
```

Merge the fields into the full shot records described in format.md and keeper.json. Do not replace the shot array with this fragment. The bundled demos omit these fields and cannot enter production. Review screenplay.txt and shotlist.json in the plan before making images. If only the script can be completed, show it and name the remaining work.

## Visual assets

Use authorized user assets or available image tools. Keep the same approved references across the cast, costume, location and story panels. If a still requires external transfer or a charge, obtain the specific authorization for that still work first. Never order video to make a still. When images are unavailable, finish independent work, show the partial package, identify the exact missing PNGs and offer a way to supply them. Do not use tests, solid colors, copied panels, a prompt gallery or generic 3D proxies as finished design sheets. File checks cannot judge visual quality.

## Client screening

Once complete, run from the installation directory.

    python3 -B scripts/studio.py review RENDER

Open review.html locally. It uses relative links, so keep the folder together. Show the actual screenplay, shot list, cast and environment sheets, storyboard panels, 3D source and preview in chat or as accessible attachments. Verify that the user can open them. Include a short continuity report. If the host cannot display a file, supply a working local package or fallback. A file path in tool output is insufficient.

Ask a single localized question after sharing the work and **end the turn**.

> Would you like to turn these shots into video through MCP, keep this package as it is, or revise it first?

Do not offer websites or models yet. A compliment, silence, prior preference, delegated creative choice or acceptance of the art is insufficient. On a later unambiguous answer, run the matching command with the actual answer excerpt passed as one literal argument. Never manufacture an answer.

    python3 -B scripts/studio.py decide RENDER no --reply "Keep the package"
    python3 -B scripts/studio.py decide RENDER revise --reply "Hold the last shot longer"
    python3 -B scripts/studio.py decide RENDER yes --reply "Show me the video options"

- **No** ends at the offline package. Do not look up providers or upload anything.
- **Revise** identifies affected shots and dependent assets. Keep the brief, build a new edition, show it and ask again. If the user withdraws an earlier yes, record no or revise immediately.
- **Yes** opens read-only discovery under providers.md. Honor any already supplied preferences, verify feasibility, and ask for missing site, model, mode, native dimensions, delivery dimensions, number of takes and other production choices. A yes grants no upload or spending permission. Obtain explicit permission for asset transfer and approval of the exact priced batch under motion.md. Keep generated media and the final edit separate.

The review binds the assembled page, visual sheets and render. Running review again starts a fresh decision. Present the new edition before recording a new reply. If the user changes only the delivery of existing approved clips, use edit.md without generating new material.
