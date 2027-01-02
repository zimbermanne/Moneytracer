package com.moneytracer.companion.ocr

import java.time.LocalDate
import java.time.format.DateTimeFormatter

data class ParsedReceipt(
    val amount: String = "",
    val currency: String = "TZS",
    val vendor: String = "",
    val date: String = LocalDate.now().format(DateTimeFormatter.ISO_LOCAL_DATE),
    val category: String = "General",
    val businessTag: String = "",
    val notes: String = ""
)

object ReceiptParser {
    private val currencyRegex = Regex("""\b(TZS|KES|UGX|RWF|EUR|GBP|USD|ZAR)\b""", RegexOption.IGNORE_CASE)
    private val totalLineRegex = Regex(
        """(?:TOTAL|AMOUNT\s+DUE|GRAND\s+TOTAL|NET\s+TOTAL|JUMLA)\s*[:\-]?\s*(?:[A-Z]{3}\s*)?([\d,]+(?:\.\d{1,2})?)""",
        RegexOption.IGNORE_CASE
    )
    private val numberRegex = Regex("""\b(\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)\b""")
    private val isoDateRegex = Regex("""\b(20\d{2}[-/]\d{2}[-/]\d{2})\b""")
    private val dmyDateRegex = Regex("""\b(\d{2})[-/](\d{2})[-/](20\d{2})\b""")

    fun parse(rawText: String): ParsedReceipt {
        val lines = rawText.lines().map { it.trim() }.filter { it.isNotEmpty() }

        val currency = currencyRegex.find(rawText)?.groupValues?.get(1)?.uppercase() ?: "TZS"

        val totalMatch = totalLineRegex.find(rawText)?.groupValues?.get(1)
        val amount = (totalMatch ?: findLargestNumber(rawText))?.replace(",", "") ?: ""

        val date = extractDate(rawText) ?: LocalDate.now().format(DateTimeFormatter.ISO_LOCAL_DATE)

        val vendor = lines.firstOrNull { line ->
            line.length >= 3 && !line.all { it.isDigit() || it == '-' || it == '/' }
        }?.take(100) ?: ""

        return ParsedReceipt(
            amount = amount,
            currency = currency,
            vendor = vendor,
            date = date,
            category = "General",
            businessTag = "",
            notes = if (rawText.isNotBlank()) "OCR: ${rawText.lines().take(3).joinToString(" | ").take(180)}" else ""
        )
    }

    private fun findLargestNumber(text: String): String? {
        return numberRegex.findAll(text)
            .mapNotNull { m ->
                val raw = m.groupValues[1]
                val value = raw.replace(",", "").toDoubleOrNull()
                if (value != null && value > 0) value to raw else null
            }
            .maxByOrNull { it.first }
            ?.second
    }

    private fun extractDate(text: String): String? {
        isoDateRegex.find(text)?.let {
            return it.groupValues[1].replace('/', '-')
        }
        dmyDateRegex.find(text)?.let { m ->
            val day = m.groupValues[1]
            val month = m.groupValues[2]
            val year = m.groupValues[3]
            return "$year-$month-$day"
        }
        return null
    }
}
