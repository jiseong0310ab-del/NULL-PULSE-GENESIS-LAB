# GENESIS 006 / Blender foundry proof

This experiment tests the cloud asset handoff, not the final motion design. The original game and earlier GENESIS studies remain untouched.

- Foundry branch: `lab/006-blender-foundry`; viewer branch: `lab/006-blender-viewer`.
- Latest corrected run: https://github.com/jiseong0310ab-del/NULL-PULSE-GENESIS-LAB/actions/runs/48802203738
- First run installed Blender 4.0.2 successfully but failed because Ubuntu's Cycles package lacks OpenImageDenoiser. Second run rendered `monolith.png` in 12.55 seconds but failed exporting GLB due to missing NumPy. Third run installs NumPy and preserves partial artifacts.
- Viewer: https://null-pulse-genesis-foundry-amayadori.vercel.app ; the published assets are fetched from the experiment branch at runtime. Reload once the foundry run succeeds. Vercel READY verifies hosting only, not asset loading or rendering.
- Real-time demo uses Three.js MatCap and two shape keys; touch compresses the object and drag rotates it. Offline mode displays Blender's source render.
- No iPhone performance or visual-quality pass claimed. No final 8-second optical choreography, no main merge.
