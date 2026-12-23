package justfatlard.cloud_kingdoms.gametest;

import justfatlard.pandorical.gametest.Curios;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.VillagerTradeTags;
import net.minecraft.world.item.trading.MerchantOffer;

/** The magic bean is a wandering trader's curio, and no longer in his usual stock. */
public final class TraderCurio implements FabricClientGameTest {
	@Override
	public void runTest(ClientGameTestContext context) {
		if (!Smoke.full()) return;
		try (TestSingleplayerContext world = context.worldBuilder().create()) {
			world.getConnection().waitForChunksRender();
			String wrong = world.getServer().computeOnServer(s -> wrong(s.overworld(), world.getConnection().getServerPlayer().blockPosition()));
			if (!wrong.isEmpty()) throw new AssertionError(wrong);
		}
		System.out.println("[cloud-kingdoms test] PASSED TraderCurio");
	}

	private static String wrong(ServerLevel level, BlockPos at) {
		MerchantOffer offer = Curios.offers(level, at, "cloud-kingdoms-justfatlard:magic_bean", 1).getFirst();
		if (!offer.getResult().getItem().toString().equals("cloud-kingdoms-justfatlard:magic_bean")) return "a trader gives " + offer.getResult();
		boolean usual = level.registryAccess().lookupOrThrow(Registries.VILLAGER_TRADE)
			.getOrThrow(VillagerTradeTags.WANDERING_TRADER_UNCOMMON).stream()
			.anyMatch(trade -> trade.unwrapKey().orElseThrow().identifier().getNamespace().equals("cloud-kingdoms-justfatlard"));
		return usual ? "the bean is still in the trader's usual stock too" : "";
	}
}
