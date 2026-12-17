# Changelog

## [0.3.1](https://github.com/JinyangWang27/ichingpy/compare/0.3.0...0.3.1) (2026-12-17)


### Documentation

* update the READMEs and docs for 0.3.0 ([#43](https://github.com/JinyangWang27/ichingpy/issues/43)) ([9bf77c3](https://github.com/JinyangWang27/ichingpy/commit/9bf77c3d47e3f07c3f5488b20f52f665be4d017e))

## [0.3.0](https://github.com/JinyangWang27/ichingpy/compare/0.2.0...0.3.0) (2026-12-16)


### Upgrading from 0.2.0

* **Judgements from earlier versions may be wrong.** The rules for choosing the text are corrected, so check any results you saved.
* `SexagenaryCycle.value` is now 1–60.
* The `stem` and `branch` of a `SexagenaryCycle` are now read-only.
* The English I-Ching texts are removed. The Chinese texts and the English Six Lines output remain.
* `from_yarrow_stalks()` now has the traditional odds, so the same seed gives a different hexagram.
* Internal tables such as `CLASH_MAPPING` can only be imported from `ichingpy.enum.branch`, not from `ichingpy.enum`.


### Features

* accept a random number generator when casting and fix yarrow stalk odds ([#41](https://github.com/JinyangWang27/ichingpy/issues/41)) ([ad57168](https://github.com/JinyangWang27/ichingpy/commit/ad5716836c223269e7548f49a9938c9524adc52a))
* add SixLinesChart and IChingReading ([#40](https://github.com/JinyangWang27/ichingpy/issues/40)) ([ec08521](https://github.com/JinyangWang27/ichingpy/commit/ec085219ba29ee6d07c097f67e275c7b03ba194b))
* add to_dict() to cycles, four pillars, trigrams and hexagrams ([#37](https://github.com/JinyangWang27/ichingpy/issues/37)) ([dd7d746](https://github.com/JinyangWang27/ichingpy/commit/dd7d746cb29c3f538c668f45ebc4d1f17165f4ad))
* ship type information and check lint, types and docs in CI ([#42](https://github.com/JinyangWang27/ichingpy/issues/42)) ([96bf60b](https://github.com/JinyangWang27/ichingpy/commit/96bf60b4735404cccb15a83288768851bce3f8ef))


### Bug Fixes

* correct judgements, line names and sexagenary cycle values ([#36](https://github.com/JinyangWang27/ichingpy/issues/36)) ([b47b9e6](https://github.com/JinyangWang27/ichingpy/commit/b47b9e6d5c5a0769b5de3ea40c0788e6804ad819))
