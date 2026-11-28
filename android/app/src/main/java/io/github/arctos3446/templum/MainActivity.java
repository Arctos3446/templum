package io.github.arctos3446.templum;

import android.os.Bundle;
import androidx.core.splashscreen.SplashScreen;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // Pantalla de carga (ícono sobre el fondo Noche) y luego el tema normal.
        SplashScreen.installSplashScreen(this);
        super.onCreate(savedInstanceState);
    }
}
