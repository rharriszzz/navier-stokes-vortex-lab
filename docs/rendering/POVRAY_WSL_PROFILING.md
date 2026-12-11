# WSL POV-Ray build and profiling, December 2026

**The useful speedup came from link-time optimization (LTO) plus profile-guided optimization (PGO).** On this WSL2 machine, it saved about eight seconds on the full Beads R345 render and 1.7 seconds on vortex frame 120. Five further configurations produced no consistent gain across both scenes. Use the round-one build for routine renders when its pixel differences are acceptable. Keep the renderer version with any reference image that must reproduce exactly.

## What was rebuilt

The Beads R345 render log identifies the September local GCC 11 build as the renderer that produced the historical reference. The original motivation for building it locally is unknown. By December the executable depended on older OpenEXR, TIFF and Boost libraries. The replacement used Ubuntu 26.04's POV-Ray source package `1:3.7.0.10-3build7`, GCC 15.2, Boost Thread 1.90, OpenEXR 3.1.13, Imath 3.1.12 and TIFF 4.7.0. Its flags matched the September build. [Beads R345 render log](https://github.com/rharriszzz/beads/blob/b6c8f56aa6fbd7cba5dacb4b50fb7c3ded1ac764/photo2/r345/output/render.log)

```text
-pipe -Wno-multichar -Wno-write-strings -fno-enforce-eh-specs -Wno-non-template-friend -s -O3 -ffast-math -march=native
```

The first rebuild exited successfully on the default-camera sphere but produced a uniform image and zero successful sphere intersections. The camera parser uses positive infinity to mark omitted fields. Comparing the marker's stored bytes fixed the fast-math build while preserving the flags. The corrected sphere matched Ubuntu in all 19,200 pixels. The installed WSL command `povray` selected this corrected native control, `/usr/local/bin/povray-native`. Ubuntu's packaged renderer was available at `/usr/bin/povray`. The LTO + PGO candidate was a separate executable. [Camera patch](evidence/wsl-povray-20261211/camera-sentinel.patch) · [Sphere scene](../../tests/scenes/centered_sphere.pov)

## How much time did the flags save?

Both projects used four workers with antialias jitter disabled on an Intel Core i7-14700F. Times are wall seconds for the full invocation, including PNG output. Each round screened candidates once, then compared the fastest candidate for each scene with that round's control in fresh pairs, alternating the order. The table uses only the confirmation pairs.

| Comparison | Scene | Control | Candidate | Change in elapsed time | RGB pixels changed vs control |
| --- | --- | ---: | ---: | ---: | ---: |
| Round 1 · installed native → LTO + PGO, two pairs | Beads, 2540×3182 | 65.97 s | 57.75 s | 12.5% shorter | 104 / 8,082,280 |
| Round 1 · installed native → LTO + PGO, two pairs | Vortex frame 120, 1280×720 | 10.68 s | 9.02 s | 15.5% shorter | 3 / 921,600 |
| Round 2 · LTO + PGO → disable GCC hot/cold splitting, three pairs | Beads, 2540×3182 | 60.60 s | 60.95 s | 0.6% longer | 0 |
| Round 2 · LTO + PGO → more GCC inlining, three pairs | Vortex frame 120, 1280×720 | 9.17 s | 9.03 s | 1.6% shorter | 0 |

The three changed vortex pixels in round one differed by one level in an 8-bit channel. On Beads, eight pixels differed by more than eight levels, with a maximum of 23. Against the September Beads reference, the December native control differed at 148 pixels and the LTO + PGO build at 164. The first full-size comparison against Ubuntu took 64.22 s native and 64.33 s packaged for Beads, and 10.35 s native and 9.55 s packaged for vortex.

Round two tested larger and smaller GCC inlining budgets, BOLT-guided code layout, disabling GCC hot/cold splitting, and BOLT on the resulting unsplit binary. The Beads finalist's paired time reductions ranged from −6.3% to +3.8%. The vortex finalist lost one of three pairs and took 9.04 s on held-out frame 200 versus 8.79 s for the previous winner. These results support keeping the round-one configuration. [All measured runs](evidence/wsl-povray-20261211/timings.csv)

## What to reproduce, and what to investigate next

1. Apply the camera patch to the Ubuntu source. To recreate the winning configuration, build with the native flags plus `-fprofile-generate=<absolute-counts-directory> -fprofile-update=atomic`. Train with Beads R345 at 381×477 and vortex frame 60 at 640×360. Clean the build objects, retain the counts, and rebuild in the same location with `-flto=4 -fprofile-use=<same-directory> -fprofile-correction` added to the native flags.
2. Check the default-camera sphere before timing. Run the two commands below from their respective repository roots with the chosen executable as `$renderer`. On a fresh vortex checkout, generate the 240 trajectory files with `python3 make_trajectories.py --frames 240`. The measured frame 120 include had SHA-256 `6a8df1a997084099d760ae37f1a5b7d390844eded33f3c9ecea7e795d3065627`. [Beads reproduction guide](https://github.com/rharriszzz/beads/blob/b6c8f56aa6fbd7cba5dacb4b50fb7c3ded1ac764/photo2/R345_REPRODUCE.md) · [Vortex scene at measurement](https://github.com/rharriszzz/navier-stokes-vortex-lab/blob/5eca3cf8ac8b5083de2323d079a17d19f1b62ede/fluid.pov)
3. Alternate the order of full-size paired runs and compare decoded RGB pixels. The CSV includes both screening and confirmation runs, tracing CPU time and RGB hashes. In round one, pixel differences are relative to the installed native control. In round two they are relative to the LTO + PGO build. Warm-ups use the control at the same resolution.

```bash
# Beads repository root
"$renderer" +Iphoto2/r345/output/scene.pov +L. +Lphoto2/r345/output \
  +W2540 +H3182 +A0.18 +AM2 +R2 -J +WT4 +FN -D +O/tmp/beads-r345.png

# Vortex repository root
"$renderer" +Ifluid.pov +KFI1 +KFF240 +KI0 +KF1 +SF120 +EF120 \
  +W1280 +H720 +A0.2 -J +WT4 +FN -D +O/tmp/vortex.png
```

The next source-level experiment worth testing is priority-queue removal during ray traversal. GNU gprofng attributed 23% of Beads samples and 53% of vortex samples to `Trace::FindIntersection` in the LTO + PGO build. About 11% of all vortex samples fell at one location in the inlined queue removal, where the last entry replaces the root. Test a single-entry fast path or fewer moves during heap removal, then repeat the paired renders and pixel checks. The measurements locate the work; the speedup from changing the queue is still unknown.
