# SAMVAAD motion library

The demo plays isolated Indian Sign Language dictionary examples. The motion
tracks in sign-motion.js are adapted data, separate from the application code.
No ISL signer has verified this avatar's rendition. It does not model full
facial grammar, sentence structure or regional variation.

## Credits

The source of the numeric tracks is [MathewSVM's ISL Avatar Runtime](https://huggingface.co/datasets/MathewSVM/isl-avatar-runtime).
The runtime lists its overall license as “other”. Confirm redistribution rights
for the adapted data before publishing or packaging this prototype.

- HELLO and DOCTOR use INCLUDE by Sridhar, Ganesan, Kumar and Khapra, 2020.
  The [INCLUDE manifest](https://huggingface.co/datasets/MathewSVM/isl-avatar-runtime/blob/main/signal_dictionary_include/manifest.json)
  identifies these tracks as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- YES, NO, THANK YOU, WATER, HELP, WAIT, PLEASE, I, NEED and WHERE come
  through the CISLR v1.5 prototype clips. See [Exploration Lab's CISLR dataset](https://huggingface.co/datasets/Exploration-Lab/CISLR)
  and [CISLR, EMNLP 2022](https://aclanthology.org/2022.emnlp-main.707/).
  The upstream dataset card lists [AFL 3.0](https://opensource.org/license/afl-3-0-php).

## Rebuild

Run `python build_sign_motion.py PATH_TO_RUNTIME` from the project root.
The CLIPS table lists the exact source shard numbers, take indices and preview
frames. Only those JSON shards are needed. The app uses the local output.

The builder selects 47 points per frame, adjusts aspect and relative depth,
smooths and quantizes positions, and fills missing inactive hands at rest.
The renderer interpolates samples and limits finger extension. Depth and
hand contact are estimates. Review each sign with a fluent local signer,
especially contact, hand orientation, movement and facial expression.
The DOCTOR clip includes a hand-to-wrist contact correction over frames 7–19.
