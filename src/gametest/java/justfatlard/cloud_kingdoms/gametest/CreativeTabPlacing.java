package justfatlard.cloud_kingdoms.gametest;

import justfatlard.cloud_kingdoms.CloudKingdoms;
import justfatlard.cloud_kingdoms.block.ModBlocks;
import justfatlard.cloud_kingdoms.item.ModItems;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * In Natural Blocks, cloud sits straight after snow and the magic bean straight after the pitcher
 * pod, the last of vanilla's seeds, and the mod has no creative tab of its own.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, CloudKingdoms.MOD_ID, session -> CreativePlacing.check(session, CloudKingdoms.MOD_ID)
			.after(CreativeModeTabs.NATURAL_BLOCKS, Items.SNOW, ModBlocks.CLOUD)
			.after(CreativeModeTabs.NATURAL_BLOCKS, Items.PITCHER_POD, ModItems.MAGIC_BEAN)
			.verify());
		System.out.println("[cloud-kingdoms test] PASSED CreativeTabPlacing");
	}
}
