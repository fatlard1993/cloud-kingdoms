package justfatlard.cloud_kingdoms.integration;

import justfatlard.cloud_kingdoms.CloudKingdoms;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelAccessor;

import java.lang.reflect.Method;

/**
 * Miniatures at chosen spots in a kingdom, made by Minicraft when it is installed: a spire's model in
 * a citadel's hall, a keepsake in a homestead, something of the dream by a tarn.
 *
 * <p>Reached by reflection, through Minicraft's {@code DreamMiniatures.standAt}, which takes only
 * vanilla types: no build dependency either way, and nothing happens without Minicraft.
 */
public final class MinicraftMiniatures {
	private MinicraftMiniatures() {}

	private static final String MINICRAFT = "minicraft-justfatlard";
	private static Method standAt;
	private static boolean missing;

	public static void stand(LevelAccessor level, BlockPos at, String what) {
		Method stand = standAt();
		if (stand == null) return;
		try {
			stand.invoke(null, level, at, what);
		} catch (ReflectiveOperationException e) {
			CloudKingdoms.LOGGER.warn("Minicraft could not stand a miniature", e);
		}
	}

	private static synchronized Method standAt() {
		if (standAt != null || missing) return standAt;
		if (!FabricLoader.getInstance().isModLoaded(MINICRAFT)) {
			missing = true;
			return null;
		}
		try {
			standAt = Class.forName("justfatlard.minicraft.dream.DreamMiniatures").getMethod("standAt",
				LevelAccessor.class, BlockPos.class, String.class);
		} catch (ReflectiveOperationException e) {
			CloudKingdoms.LOGGER.warn("Minicraft is installed but has no way to stand a miniature", e);
			missing = true;
		}
		return standAt;
	}
}
