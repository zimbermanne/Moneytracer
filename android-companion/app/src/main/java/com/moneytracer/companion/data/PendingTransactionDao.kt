package com.moneytracer.companion.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface PendingTransactionDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(tx: PendingTransaction): Long

    @Query("SELECT * FROM pending_transactions WHERE synced = 0 ORDER BY created_at ASC")
    suspend fun getUnsynced(): List<PendingTransaction>

    @Query("SELECT COUNT(*) FROM pending_transactions WHERE synced = 0")
    fun observePendingCount(): Flow<Int>

    @Query("UPDATE pending_transactions SET synced = 1 WHERE id = :id")
    suspend fun markSynced(id: Long)
}
