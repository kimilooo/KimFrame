# Production contract
Copy the structure of example.json. The agent creates the film manifest from the conversation. The renderer does not interpret natural language. Keep ten nonempty answers in interview order, including delegated choices. Keep notes in optional fields such as language, screenplay, cast, style and sound_map. Project state travels with film.json.

- size is [width,height] in even pixels. Prefer 360 by 640 for portrait CPU drafts or reverse for landscape. fps is 24, 25 or 30. total_frames equals the sum of shot frames. Times are zero-based and end-exclusive.
- World coordinates use metres with Y up. A camera at positive Z looking toward the origin sees positive X on the right. Keep all cameras outside geometry and avoid looking straight up or down.
- Each named body has at (centre), half (three half-extents, first is the sphere radius), shape (box or sphere), linear RGB color and optional glow. A floor with top at zero receives a grid and a reflection. Light is a separate point, with RGB tint and power. Glow alone does not illuminate neighbors.
- eye, aim, light and each motion entry contain [start,end] vectors. Use ease true for smooth starts and stops, false for constant speed. Unlisted bodies reset to world.at each shot. Explicitly carry each moving body's prior endpoint into the next shot. Separate head, torso and limb proxies can move together by applying the same translation. This engine has no rigging, cloth or mesh importer.
- vfov is vertical field of view in degrees. For a given active sensor height H and focal length F in the same units, use 2 atan(H/(2 F)) converted to degrees. Use one continuous movement per shot. Record purpose, action, camera, sound and cut. Action and camera must match the vectors. The generated prompt uses look, action, camera, vfov and sound. The reference carries geometry.
- Render cost scales with bodies times pixels times frames. Lower resolution before sacrificing timing. Use plan mode to prepare prompts without compiling. Keep the previous run intact.

## Camera and delivery
Optional shot.turn moves the eye sideways in metres using a sine arch. shot.arc adds a parabolic vertical offset in metres to the light. A body with follow_light set to true follows that light, overriding its own motion. Validate camera aim after easing. The renderer writes camera.json for each actual frame and a timed script.txt derived from the creative breakdown.

For new productions set delivery to [width,height]. Keep size as the cheaper preview dimensions with the same aspect. The source model's native size belongs in the reviewed request. A source of 1080p and a requested 720p delivery are independent choices. See motion.md for the checked handoff and edit.md for exports.
