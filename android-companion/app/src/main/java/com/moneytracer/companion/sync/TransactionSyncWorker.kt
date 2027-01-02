package com.moneytracer.companion.sync

import android.content.Context
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.moneytracer.companion.BuildConfig
import com.moneytracer.companion.data.AppDatabase
import com.moneytracer.companion.network.TransactionIngestApi
import com.moneytracer.companion.network.TransactionIngestPayload
import java.util.concurrent.TimeUnit

class TransactionSyncWorker(
    appContext: Context,
    params: WorkerParameters
) : CoroutineWorker(appContext, params) {

    override suspend fun doWork(): Result {
        val dao = AppDatabase.getInstance(applicationContext).pendingTransactionDao()
        val pending = dao.getUnsynced()
        if (pending.isEmpty()) return Result.success()

        val apiKey = BuildConfig.MOBILE_INGEST_API_KEY.trim()
        if (apiKey.isEmpty()) return Result.retry()

        val api = TransactionIngestApi.create()
        val authHeader = "Bearer $apiKey"
        var allSucceeded = true

        for (tx in pending) {
            try {
                val response = api.ingestTransaction(
                    authorization = authHeader,
                    payload = TransactionIngestPayload(
                        type = tx.type,
                        amount = tx.amount,
                        currency = tx.currency,
                        vendor = tx.vendor,
                        date = tx.date,
                        category = tx.category,
                        businessTag = tx.businessTag,
                        notes = tx.notes,
                        source = tx.source,
                        clientTxId = tx.clientTxId
                    )
                )
                if (response.isSuccessful && (response.code() == 200 || response.code() == 201)) {
                    dao.markSynced(tx.id)
                } else {
                    allSucceeded = false
                }
            } catch (_: Exception) {
                allSucceeded = false
            }
        }

        return if (allSucceeded) Result.success() else Result.retry()
    }

    companion object {
        private const val UNIQUE_WORK_NAME = "moneytracer_pending_tx_sync"

        fun enqueue(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()

            val request = OneTimeWorkRequestBuilder<TransactionSyncWorker>()
                .setConstraints(constraints)
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 15, TimeUnit.SECONDS)
                .build()

            WorkManager.getInstance(context).enqueueUniqueWork(
                UNIQUE_WORK_NAME,
                ExistingWorkPolicy.REPLACE,
                request
            )
        }
    }
}
