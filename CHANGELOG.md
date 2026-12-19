# Changelog

## [0.4.0](https://github.com/JinyangWang27/ichingpy/compare/0.3.1...0.4.0) (2026-12-19)


### Features

* add 伏神, 月破 and 日破/暗动 to Six Lines charts ([f2f25b4](https://github.com/JinyangWang27/ichingpy/commit/f2f25b430380ef844f91ef98951b33c5b042a08b))
* add 冲实, 冲散 and 真空/假空 to Six Lines charts ([1181f64](https://github.com/JinyangWang27/ichingpy/commit/1181f640386a40ebb1fd577429bd65fd104ae3dc))
* **six-lines:** add line changes, recitation, combinations, growth stages and lone lines ([6ce7366](https://github.com/JinyangWang27/ichingpy/commit/6ce7366b686f8c1211bc799ec27a1429703f527f))
* **six-lines:** add 用神, 元神/忌神/仇神, 两现 and 飞伏 rules ([102d442](https://github.com/JinyangWang27/ichingpy/commit/102d4429c0f3344bda7d0f51e8b5da99b1613f71))
* **six-lines:** add 用神, 元神/忌神/仇神, 两现 and 飞伏 rules ([#53](https://github.com/JinyangWang27/ichingpy/issues/53)) ([cfea90b](https://github.com/JinyangWang27/ichingpy/commit/cfea90bdf70ac8a2cac3914d456ad3ea09ea367c))


### Bug Fixes

* **six-lines:** clear god states when the useful god changes ([72cfcdb](https://github.com/JinyangWang27/ichingpy/commit/72cfcdbfc1d901e9ef54d079c71794eb632ea611))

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
