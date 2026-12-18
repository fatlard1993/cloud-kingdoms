# Cloud Kingdoms

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/cloud-kingdoms"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Clouds you can land on: seven kinds of floating island in the overworld cloud layer, each with its own ruins, garrison and loot, plus a magic bean that grows a beanstalk up to them.

From the ground a kingdom looks like the rest of the cloud layer. Its underside is flat at y=192, where the client draws clouds, and its outline is squared off to a 6-block grid, so from below it reads as weather.

![A citadel in the cloud layer: terraces of cloud, a chest, and the giant that guards it](screenshots/citadel.jpg)

## The few things worth knowing

- **A magic bean is the way up** for anyone without an elytra. Plant one on top of a solid block, with water within four blocks of the roots or open sky above them, and at nightfall it grows a beanstalk to ten blocks above the cloud layer.
- **Seven tiers**, from a bank of buried caches to a citadel with a giant, a tarn with nothing hostile on it, and an End ship crashed into the deck.
- **Cloud mines with a shovel and drops only with Silk Touch.** Landing on it does no fall damage from any height, and below y=192 it floats up.

## Finding one

Kingdoms sit over any overworld biome. Two tiers can be spotted from the ground: a **tarn rains** out of its underside and a **forge smokes** out of its own.

With cheats on, `/locate structure cloud-kingdoms-justfatlard:cloud_spire` finds the nearest spire, and `/cloudkingdom spire` builds one in the sky over where you stand. Any tier works in either: bank, tarn, spire, forge, homestead, citadel or wreck.

## Advancements

| | |
|---|---|
| **Worth More Than a Cow** | Come by a magic bean |
| **Head in the Clouds** | Stand on a cloud |
| **Fee-Fi-Fo-Fum** | Take a piece of cloud for yourself |

## Learn more

- [Magic beans](docs/magic-beans.md): where beans turn up, planting one, and the beanstalk.
- [The seven tiers](docs/tiers.md): each tier's size, buildings, garrison and chests.
- [Cloud blocks](docs/cloud-blocks.md): how cloud rises, what stops it, and how it leaks.
- [With other mods](docs/other-mods.md): Village Quests, Block Tip and Minicraft.

## For server owners

### Pandorical

Cloud Kingdoms goes on the server only, with [Fabric API](https://modrinth.com/mod/fabric-api), and **[Pandorical](https://github.com/fatlard1993/pandorical) is required there and on every player's client**: the cloud and the beanstalk are new blocks and the magic bean is a new item, and a client without Pandorical has no entry for them.

### Finding and building one

```
/locate structure cloud-kingdoms-justfatlard:cloud_spire
```

The structures are `cloud_bank`, `cloud_tarn`, `cloud_spire`, `cloud_forge`, `cloud_homestead`, `cloud_citadel` and `cloud_wreck`. They generate over any overworld biome.

An op can build one in the sky over where they are standing:

```
/cloudkingdom citadel          # random seed
/cloudkingdom citadel 12345    # reproducible
```

The tier is one of `bank`, `tarn`, `spire`, `forge`, `homestead`, `citadel` or `wreck`.

### Rarity

Structure-set spacing in chunks (a data pack can change any of them):

| Bank | Tarn | Spire | Forge | Homestead | Citadel | Wreck |
|---|---|---|---|---|---|---|
| 64 | 112 | 144 | 208 | 288 | 320 | 384 |

### Data packs

What moors a rising cloud is the block tag `cloud-kingdoms-justfatlard:anchors_cloud`, slime and honey to begin with, which a data pack can extend.

### Development

Installing and how a kingdom is generated are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
