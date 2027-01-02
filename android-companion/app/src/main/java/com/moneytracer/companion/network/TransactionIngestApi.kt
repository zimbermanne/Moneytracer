package com.moneytracer.companion.network

import com.google.gson.annotations.SerializedName
import com.moneytracer.companion.BuildConfig
import okhttp3.OkHttpClient
import retrofit2.Response
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.Header
import retrofit2.http.POST
import java.util.concurrent.TimeUnit

data class TransactionIngestPayload(
    val type: String,
    val amount: Double,
    val currency: String,
    val vendor: String?,
    val date: String,
    val category: String?,
    @SerializedName("business_tag") val businessTag: String?,
    val notes: String?,
    val source: String = "android_ocr",
    @SerializedName("client_tx_id") val clientTxId: String
)

interface TransactionIngestApi {
    @POST("api/transactions/ingest")
    suspend fun ingestTransaction(
        @Header("Authorization") authorization: String,
        @Body payload: TransactionIngestPayload
    ): Response<Map<String, Any>>

    companion object {
        fun create(): TransactionIngestApi {
            val baseUrl = BuildConfig.MONEYTRACER_API_BASE_URL.trimEnd('/') + "/"
            val client = OkHttpClient.Builder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .build()

            return Retrofit.Builder()
                .baseUrl(baseUrl)
                .client(client)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
                .create(TransactionIngestApi::class.java)
        }
    }
}
