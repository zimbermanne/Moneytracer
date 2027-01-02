package com.moneytracer.companion.data

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "pending_transactions")
data class PendingTransaction(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    @ColumnInfo(name = "client_tx_id") val clientTxId: String,
    val type: String = "expense",
    val amount: Double,
    val currency: String = "TZS",
    val vendor: String?,
    val date: String,
    val category: String?,
    @ColumnInfo(name = "business_tag") val businessTag: String?,
    val notes: String?,
    val source: String = "android_ocr",
    val synced: Boolean = false,
    @ColumnInfo(name = "created_at") val createdAt: Long = System.currentTimeMillis()
)
