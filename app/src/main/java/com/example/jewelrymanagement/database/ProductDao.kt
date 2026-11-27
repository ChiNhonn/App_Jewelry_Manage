package com.example.jewelrymanagement.database

import android.content.ContentValues
import android.content.Context
import android.database.Cursor
import android.database.sqlite.SQLiteDatabase
import com.example.jewelrymanagement.models.Product
import com.example.jewelrymanagement.utils.DateUtils
import com.example.jewelrymanagement.utils.ProductImageUtils

class ProductDao(context: Context) {
    private val appContext = context.applicationContext
    private val dbHelper = DatabaseHelper.getInstance(context)

    companion object {
        private val SELECT_WITH_CATEGORY = """
            SELECT p.*, c.${DatabaseHelper.COL_CAT_NAME} AS category_name
            FROM ${DatabaseHelper.TABLE_PRODUCTS} p
            LEFT JOIN ${DatabaseHelper.TABLE_CATEGORIES} c ON p.${DatabaseHelper.COL_PROD_CATEGORY_ID} = c.${DatabaseHelper.COL_CAT_ID}
        """.trimIndent()

        fun fromCursor(cursor: Cursor): Product {
            fun str(col: String): String {
                val i = cursor.getColumnIndex(col)
                return if (i >= 0 && !cursor.isNull(i)) cursor.getString(i) else ""
            }
            return Product(
                id = cursor.getLong(cursor.getColumnIndexOrThrow(DatabaseHelper.COL_PROD_ID)),
                name = str(DatabaseHelper.COL_PROD_NAME),
                description = str(DatabaseHelper.COL_PROD_DESCRIPTION),
                price = cursor.getDouble(cursor.getColumnIndexOrThrow(DatabaseHelper.COL_PROD_PRICE)),
                quantity = cursor.getInt(cursor.getColumnIndexOrThrow(DatabaseHelper.COL_PROD_QUANTITY)),
                categoryId = cursor.getLong(cursor.getColumnIndexOrThrow(DatabaseHelper.COL_PROD_CATEGORY_ID)),
                categoryName = str("category_name"),
                material = str(DatabaseHelper.COL_PROD_MATERIAL),
                weight = str(DatabaseHelper.COL_PROD_WEIGHT),
                imageName = str(DatabaseHelper.COL_PROD_IMAGE_NAME).ifBlank { "img_jewelry_placeholder" },
                createdAt = str(DatabaseHelper.COL_PROD_CREATED_AT),
                gemType = str(DatabaseHelper.COL_PROD_GEM_TYPE),
                purity = str(DatabaseHelper.COL_PROD_PURITY),
                size = str(DatabaseHelper.COL_PROD_SIZE),
                warranty = str(DatabaseHelper.COL_PROD_WARRANTY)
            )
        }
    }

    fun insert(product: Product): Long {
        val cv = toValues(product).apply { put(DatabaseHelper.COL_PROD_CREATED_AT, DateUtils.now()) }
        return dbHelper.writableDatabase.insert(DatabaseHelper.TABLE_PRODUCTS, null, cv)
    }

    fun update(product: Product): Boolean =
        dbHelper.writableDatabase.update(
            DatabaseHelper.TABLE_PRODUCTS, toValues(product),
            "${DatabaseHelper.COL_PROD_ID} = ?",
            arrayOf(product.id.toString())
        ) > 0

    /**
     * Stops selling: renames to "[Ngừng kinh doanh] ...", sets stock to 0 and removes it from every cart.
     * Resuming only drops the prefix; the admin sets new stock when editing the product.
     */
    fun setDiscontinued(productId: Long, discontinued: Boolean): Pair<Boolean, String> {
        val db = dbHelper.writableDatabase
        db.beginTransaction()
        try {
            val product = getById(productId) ?: return Pair(false, "Không tìm thấy sản phẩm!")
            if (product.isDiscontinued == discontinued) {
                return Pair(false, if (discontinued) "Sản phẩm đã ngừng kinh doanh từ trước." else "Sản phẩm đang được bán.")
            }
            val cv = ContentValues()
            if (discontinued) {
                cv.put(DatabaseHelper.COL_PROD_NAME, "${Product.DISCONTINUED_PREFIX} ${product.name}")
                cv.put(DatabaseHelper.COL_PROD_QUANTITY, 0)
                db.delete(DatabaseHelper.TABLE_CART, "${DatabaseHelper.COL_CART_PROD_ID} = ?", arrayOf(productId.toString()))
            } else {
                cv.put(DatabaseHelper.COL_PROD_NAME, product.name.removePrefix(Product.DISCONTINUED_PREFIX).trim())
            }
            db.update(DatabaseHelper.TABLE_PRODUCTS, cv, "${DatabaseHelper.COL_PROD_ID} = ?", arrayOf(productId.toString()))
            db.setTransactionSuccessful()
            return Pair(
                true,
                if (discontinued) "Đã ngừng kinh doanh sản phẩm. Tồn kho về 0 và sản phẩm được bỏ khỏi mọi giỏ hàng."
                else "Đã mở bán lại. Hãy sửa sản phẩm để nhập tồn kho mới."
            )
        } catch (e: Exception) {
            return Pair(false, "Không thể cập nhật sản phẩm: ${e.message}")
        } finally {
            db.endTransaction()
        }
    }

    /**
     * Deletes the product row. Past orders keep the name and prices stored on their lines;
     * only the link to the product is cleared. Its reviews, favorites, cart lines and promotion
     * targets are removed with it.
     */
    fun deletePermanently(productId: Long): Pair<Boolean, String> {
        val db = dbHelper.writableDatabase
        var imageName: String? = null
        db.beginTransaction()
        try {
            imageName = deleteProductRow(db, productId) ?: return Pair(false, "Không tìm thấy sản phẩm!")
            db.setTransactionSuccessful()
        } catch (e: Exception) {
            return Pair(false, "Không thể xóa sản phẩm: ${e.message}")
        } finally {
            db.endTransaction()
        }
        ProductImageUtils.delete(appContext, imageName)
        return Pair(true, "Đã xóa vĩnh viễn sản phẩm. Lịch sử đơn hàng vẫn giữ tên và giá lúc mua.")
    }

    fun countOrdersContaining(productId: Long): Int =
        dbHelper.readableDatabase.rawQuery(
            "SELECT COUNT(DISTINCT ${DatabaseHelper.COL_DETAIL_ORDER_ID}) FROM ${DatabaseHelper.TABLE_ORDER_DETAILS} WHERE ${DatabaseHelper.COL_DETAIL_PROD_ID} = ?",
            arrayOf(productId.toString())
        ).use { c -> if (c.moveToFirst()) c.getInt(0) else 0 }

    /** Must run inside a transaction. Returns the deleted product's imageName, or null if it did not exist. */
    internal fun deleteProductRow(db: SQLiteDatabase, productId: Long): String? {
        val id = arrayOf(productId.toString())
        val imageName = db.rawQuery(
            "SELECT ${DatabaseHelper.COL_PROD_IMAGE_NAME} FROM ${DatabaseHelper.TABLE_PRODUCTS} WHERE ${DatabaseHelper.COL_PROD_ID} = ?",
            id
        ).use { c -> if (c.moveToFirst()) c.getString(0).orEmpty() else null } ?: return null

        db.update(
            DatabaseHelper.TABLE_ORDER_DETAILS,
            ContentValues().apply { putNull(DatabaseHelper.COL_DETAIL_PROD_ID) },
            "${DatabaseHelper.COL_DETAIL_PROD_ID} = ?", id
        )
        db.update(
            DatabaseHelper.TABLE_NOTIFICATIONS,
            ContentValues().apply { putNull(DatabaseHelper.COL_NOTIF_PROD_ID) },
            "${DatabaseHelper.COL_NOTIF_PROD_ID} = ?", id
        )
        db.delete(DatabaseHelper.TABLE_CART, "${DatabaseHelper.COL_CART_PROD_ID} = ?", id)
        db.delete(DatabaseHelper.TABLE_FAVORITES, "${DatabaseHelper.COL_FAV_PROD_ID} = ?", id)
        db.delete(DatabaseHelper.TABLE_REVIEWS, "${DatabaseHelper.COL_REVIEW_PROD_ID} = ?", id)
        db.delete(DatabaseHelper.TABLE_PROMO_TARGETS, "${DatabaseHelper.COL_PT_PROD_ID} = ?", id)
        if (db.delete(DatabaseHelper.TABLE_PRODUCTS, "${DatabaseHelper.COL_PROD_ID} = ?", id) != 1) {
            throw IllegalStateException("Sản phẩm vừa bị thay đổi, vui lòng tải lại")
        }
        return imageName
    }

    fun getById(id: Long): Product? =
        query("$SELECT_WITH_CATEGORY WHERE p.${DatabaseHelper.COL_PROD_ID} = ?", arrayOf(id.toString())).firstOrNull()

    fun getByIds(ids: List<Long>): List<Product> {
        if (ids.isEmpty()) return emptyList()
        val placeholders = ids.joinToString(",") { "?" }
        val found = query(
            "$SELECT_WITH_CATEGORY WHERE p.${DatabaseHelper.COL_PROD_ID} IN ($placeholders)",
            ids.map { it.toString() }.toTypedArray()
        ).associateBy { it.id }
        return ids.mapNotNull { found[it] }
    }

    fun getAll(): List<Product> =
        query("$SELECT_WITH_CATEGORY ORDER BY p.${DatabaseHelper.COL_PROD_ID} DESC", null)

    fun searchAndFilter(
        nameQuery: String = "",
        categoryId: Long = 0,
        stockFilter: String = "ALL", // "ALL", "IN_STOCK", "OUT_OF_STOCK", "LOW_STOCK"
        sortByPrice: String = "NONE" // "NONE", "ASC", "DESC"
    ): List<Product> {
        val conditions = mutableListOf<String>()
        val args = mutableListOf<String>()

        if (nameQuery.isNotBlank()) {
            conditions.add("p.${DatabaseHelper.COL_PROD_NAME} LIKE ?")
            args.add("%${nameQuery.trim()}%")
        }
        if (categoryId > 0) {
            conditions.add("p.${DatabaseHelper.COL_PROD_CATEGORY_ID} = ?")
            args.add(categoryId.toString())
        }
        when (stockFilter) {
            "IN_STOCK" -> conditions.add("p.${DatabaseHelper.COL_PROD_QUANTITY} > 0")
            "OUT_OF_STOCK" -> conditions.add("p.${DatabaseHelper.COL_PROD_QUANTITY} <= 0")
            "LOW_STOCK" -> conditions.add("p.${DatabaseHelper.COL_PROD_QUANTITY} > 0 AND p.${DatabaseHelper.COL_PROD_QUANTITY} <= 5")
        }

        val where = if (conditions.isNotEmpty()) "WHERE " + conditions.joinToString(" AND ") else ""
        val order = when (sortByPrice) {
            "ASC" -> "ORDER BY p.${DatabaseHelper.COL_PROD_PRICE} ASC"
            "DESC" -> "ORDER BY p.${DatabaseHelper.COL_PROD_PRICE} DESC"
            else -> "ORDER BY p.${DatabaseHelper.COL_PROD_ID} DESC"
        }
        return query("$SELECT_WITH_CATEGORY $where $order", if (args.isEmpty()) null else args.toTypedArray())
    }

    fun getLowStockProducts(threshold: Int = 5): List<Product> =
        query(
            "$SELECT_WITH_CATEGORY WHERE p.${DatabaseHelper.COL_PROD_QUANTITY} <= ? ORDER BY p.${DatabaseHelper.COL_PROD_QUANTITY} ASC",
            arrayOf(threshold.toString())
        )

    /** Units sold in non-cancelled orders. */
    fun getBestSellers(limit: Int = 5): List<Pair<Product, Int>> {
        val list = mutableListOf<Pair<Product, Int>>()
        val sql = """
            SELECT p.*, c.${DatabaseHelper.COL_CAT_NAME} AS category_name, SUM(d.${DatabaseHelper.COL_DETAIL_QUANTITY}) AS total_sold
            FROM ${DatabaseHelper.TABLE_ORDER_DETAILS} d
            INNER JOIN ${DatabaseHelper.TABLE_ORDERS} o ON o.${DatabaseHelper.COL_ORDER_ID} = d.${DatabaseHelper.COL_DETAIL_ORDER_ID}
            INNER JOIN ${DatabaseHelper.TABLE_PRODUCTS} p ON d.${DatabaseHelper.COL_DETAIL_PROD_ID} = p.${DatabaseHelper.COL_PROD_ID}
            LEFT JOIN ${DatabaseHelper.TABLE_CATEGORIES} c ON p.${DatabaseHelper.COL_PROD_CATEGORY_ID} = c.${DatabaseHelper.COL_CAT_ID}
            WHERE o.${DatabaseHelper.COL_ORDER_STATUS} <> ?
            GROUP BY p.${DatabaseHelper.COL_PROD_ID}
            ORDER BY total_sold DESC
            LIMIT ?
        """.trimIndent()
        dbHelper.readableDatabase.rawQuery(sql, arrayOf(DatabaseHelper.STATUS_CANCELLED, limit.toString())).use { c ->
            while (c.moveToNext()) list.add(fromCursor(c) to c.getInt(c.getColumnIndexOrThrow("total_sold")))
        }
        return list
    }

    fun updateStock(productId: Long, newStock: Int): Boolean {
        val cv = ContentValues().apply { put(DatabaseHelper.COL_PROD_QUANTITY, newStock.coerceAtLeast(0)) }
        return dbHelper.writableDatabase.update(
            DatabaseHelper.TABLE_PRODUCTS, cv,
            "${DatabaseHelper.COL_PROD_ID} = ?",
            arrayOf(productId.toString())
        ) > 0
    }

    fun getProductCount(): Int {
        dbHelper.readableDatabase.rawQuery("SELECT COUNT(*) FROM ${DatabaseHelper.TABLE_PRODUCTS}", null).use { c ->
            return if (c.moveToFirst()) c.getInt(0) else 0
        }
    }

    fun getAllProducts(): List<Product> = getAll()
    fun getProductById(id: Long): Product? = getById(id)

    private fun query(sql: String, args: Array<String>?): List<Product> {
        val list = mutableListOf<Product>()
        dbHelper.readableDatabase.rawQuery(sql, args).use { c -> while (c.moveToNext()) list.add(fromCursor(c)) }
        return list
    }

    private fun toValues(product: Product) = ContentValues().apply {
        put(DatabaseHelper.COL_PROD_NAME, product.name.trim())
        put(DatabaseHelper.COL_PROD_DESCRIPTION, product.description.trim())
        put(DatabaseHelper.COL_PROD_PRICE, product.price)
        put(DatabaseHelper.COL_PROD_QUANTITY, product.quantity)
        put(DatabaseHelper.COL_PROD_CATEGORY_ID, product.categoryId)
        put(DatabaseHelper.COL_PROD_MATERIAL, product.material.trim())
        put(DatabaseHelper.COL_PROD_WEIGHT, product.weight.trim())
        put(DatabaseHelper.COL_PROD_IMAGE_NAME, product.imageName)
        put(DatabaseHelper.COL_PROD_GEM_TYPE, product.gemType.trim())
        put(DatabaseHelper.COL_PROD_PURITY, product.purity.trim())
        put(DatabaseHelper.COL_PROD_SIZE, product.size.trim())
        put(DatabaseHelper.COL_PROD_WARRANTY, product.warranty.trim())
    }
}
