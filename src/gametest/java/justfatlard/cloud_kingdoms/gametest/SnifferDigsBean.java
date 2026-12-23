package justfatlard.cloud_kingdoms.gametest;

import justfatlard.pandorical.gametest.LootFinds;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import net.minecraft.world.level.storage.loot.predicates.LootItemRandomChanceCondition;

import java.util.Map;

/** A sniffer digs up a magic bean now and then, beside the seeds the game gives it as often as ever and what another mod adds to the same table. */
public final class SnifferDigsBean implements FabricClientGameTest, ModInitializer {
	/** Another mod with something of its own for a sniffer to dig up. */
	@Override
	public void onInitialize() {
		LootTableEvents.MODIFY.register((key, table, source, registries) -> {
			if (key != BuiltInLootTables.SNIFFER_DIGGING) return;
			table.withPool(LootPool.lootPool().when(LootItemRandomChanceCondition.randomChance(0.05F)).add(LootItem.lootTableItem(Items.SPONGE)));
		});
	}

	@Override
	public void runTest(ClientGameTestContext context) {
		if (!Smoke.full()) return;
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			world.getConnection().waitForChunksRender();
			String wrong = world.getServer().computeOnServer(s -> wrong(s.overworld(), world.getConnection().getServerPlayer().blockPosition()));
			if (!wrong.isEmpty()) throw new AssertionError(wrong);
		}
		System.out.println("[cloud-kingdoms test] PASSED SnifferDigsBean");
	}

	private static String wrong(ServerLevel level, BlockPos at) {
		return LootFinds.wrong(level, at, BuiltInLootTables.SNIFFER_DIGGING, Map.of(
			"1 cloud-kingdoms-justfatlard:magic_bean", 0.01,
			"1 minecraft:sponge", 0.05), 20_000);
	}
}
