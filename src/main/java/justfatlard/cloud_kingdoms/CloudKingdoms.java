package justfatlard.cloud_kingdoms;

import justfatlard.cloud_kingdoms.block.ModBlocks;
import justfatlard.cloud_kingdoms.command.CloudKingdomCommand;
import justfatlard.cloud_kingdoms.item.BeanLoot;
import justfatlard.cloud_kingdoms.item.ModItems;
import justfatlard.cloud_kingdoms.worldgen.CloudStructureRegistration;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class CloudKingdoms implements ModInitializer {

	public static final String MOD_ID = "cloud-kingdoms-justfatlard";
	public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

	@Override
	public void onInitialize() {
		justfatlard.pandorical.api.PandoricalApi.commandHelp().describe("/cloudkingdom", "For operators: build a cloud citadel in the sky over where you stand");
		ModBlocks.register();
		ModItems.register();
		BeanLoot.register();
		Finds.register();
		CloudStructureRegistration.register();

		// Cloud with snow, the block a client stands it in with; the bean with the seeds it is
		// planted like.
		CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.NATURAL_BLOCKS).register(output -> {
			output.insertAfter(Items.SNOW, ModBlocks.CLOUD);
			output.insertAfter(Items.PITCHER_POD, ModItems.MAGIC_BEAN);
		});

		CommandRegistrationCallback.EVENT.register(
			(dispatcher, registryAccess, environment) -> CloudKingdomCommand.register(dispatcher));

		// Guarded, and the guard is the reason the call sits behind its own class: naming a
		// block-tip type here would load it whether or not block-tip is installed.
		if (net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("block-tip")) {
			justfatlard.cloud_kingdoms.integration.CloudTipRegistration.register();
		}

		// Same guard, same reason: CloudQuestRegistration names village-quests types outright.
		if (net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("village-quests-justfatlard")) {
			justfatlard.cloud_kingdoms.integration.CloudQuestRegistration.register();
		}

		LOGGER.info("Cloud Kingdoms loaded");
	}
}
