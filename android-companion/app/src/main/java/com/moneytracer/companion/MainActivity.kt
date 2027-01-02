package com.moneytracer.companion

import android.Manifest
import android.annotation.SuppressLint
import android.content.pm.PackageManager
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.DocumentScanner
import androidx.compose.material3.Badge
import androidx.compose.material3.BadgedBox
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import com.moneytracer.companion.data.AppDatabase
import com.moneytracer.companion.data.PendingTransaction
import com.moneytracer.companion.sync.TransactionSyncWorker
import com.moneytracer.companion.ui.ReceiptScannerScreen
import kotlinx.coroutines.launch
import java.util.UUID

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        TransactionSyncWorker.enqueue(this)

        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    MoneyTracerCompanionApp()
                }
            }
        }
    }
}

private class NativeBridge(
    private val onOpenScanner: () -> Unit
) {
    @JavascriptInterface
    fun openReceiptScanner() {
        onOpenScanner()
    }
}

@SuppressLint("SetJavaScriptEnabled")
@Composable
private fun MoneyTracerCompanionApp() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val dao = remember { AppDatabase.getInstance(context).pendingTransactionDao() }
    val pendingCount by dao.observePendingCount().collectAsState(initial = 0)

    var showScanner by remember { mutableStateOf(false) }

    val cameraPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            showScanner = true
        } else {
            Toast.makeText(
                context,
                "Camera permission is required to scan receipts.",
                Toast.LENGTH_LONG
            ).show()
        }
    }

    val openScannerWithPermission: () -> Unit = {
        val granted = ContextCompat.checkSelfPermission(
            context,
            Manifest.permission.CAMERA
        ) == PackageManager.PERMISSION_GRANTED
        if (granted) {
            showScanner = true
        } else {
            cameraPermissionLauncher.launch(Manifest.permission.CAMERA)
        }
    }

    if (showScanner) {
        ReceiptScannerScreen(
            onBack = { showScanner = false },
            onConfirmSave = { parsed ->
                scope.launch {
                    dao.insert(
                        PendingTransaction(
                            clientTxId = UUID.randomUUID().toString(),
                            type = "expense",
                            amount = parsed.amount.toDouble(),
                            currency = parsed.currency,
                            vendor = parsed.vendor.ifBlank { null },
                            date = parsed.date,
                            category = parsed.category.ifBlank { null },
                            businessTag = parsed.businessTag.ifBlank { null },
                            notes = parsed.notes.ifBlank { null },
                            source = "android_ocr"
                        )
                    )
                    TransactionSyncWorker.enqueue(context)
                    Toast.makeText(
                        context,
                        "Saved offline. Sync queued.",
                        Toast.LENGTH_SHORT
                    ).show()
                    showScanner = false
                }
            }
        )
    } else {
        Box(modifier = Modifier.fillMaxSize()) {
            AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { ctx ->
                    WebView(ctx).apply {
                        settings.javaScriptEnabled = true
                        settings.domStorageEnabled = true
                        settings.cacheMode = WebSettings.LOAD_DEFAULT
                        webViewClient = WebViewClient()
                        addJavascriptInterface(
                            NativeBridge {
                                post { openScannerWithPermission() }
                            },
                            "NativeBridge"
                        )
                        loadUrl(BuildConfig.MONEYTRACER_WEB_URL)
                    }
                }
            )

            ExtendedFloatingActionButton(
                onClick = openScannerWithPermission,
                modifier = Modifier
                    .align(Alignment.BottomEnd)
                    .padding(20.dp),
                icon = {
                    BadgedBox(
                        badge = {
                            if (pendingCount > 0) {
                                Badge { Text(pendingCount.toString()) }
                            }
                        }
                    ) {
                        Icon(
                            Icons.Default.DocumentScanner,
                            contentDescription = "Scan Receipt"
                        )
                    }
                },
                text = { Text("Scan Receipt") }
            )
        }
    }
}
