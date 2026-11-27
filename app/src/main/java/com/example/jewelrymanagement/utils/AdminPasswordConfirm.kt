package com.example.jewelrymanagement.utils

import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.example.jewelrymanagement.database.UserDao
import com.example.jewelrymanagement.databinding.DialogConfirmPasswordBinding
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Asks the logged-in admin to re-enter their password before a destructive action. */
object AdminPasswordConfirm {

    fun show(
        activity: AppCompatActivity,
        title: String,
        message: String,
        confirmLabel: String,
        onConfirmed: () -> Unit
    ) {
        val session = SessionManager(activity)
        val dialogBinding = DialogConfirmPasswordBinding.inflate(activity.layoutInflater)
        dialogBinding.tvConfirmPasswordMessage.text = message
        val dialog = AlertDialog.Builder(activity)
            .setTitle(title)
            .setView(dialogBinding.root)
            .setPositiveButton(confirmLabel, null)
            .setNegativeButton("Hủy", null)
            .create()

        dialog.setOnShowListener {
            val btnConfirm = dialog.getButton(AlertDialog.BUTTON_POSITIVE)
            btnConfirm.setTextColor(activity.getColor(com.example.jewelrymanagement.R.color.stock_out))
            btnConfirm.setOnClickListener {
                val password = dialogBinding.etConfirmPassword.text?.toString().orEmpty()
                if (password.isEmpty()) {
                    dialogBinding.tilConfirmPassword.error = "Vui lòng nhập mật khẩu"
                    return@setOnClickListener
                }
                if (!session.isLoggedIn() || !session.isAdmin()) {
                    dialog.dismiss()
                    return@setOnClickListener
                }
                dialogBinding.tilConfirmPassword.error = null
                btnConfirm.isEnabled = false
                activity.lifecycleScope.launch {
                    val ok = withContext(Dispatchers.IO) {
                        UserDao(activity).checkPassword(session.getUserId(), password)
                    }
                    btnConfirm.isEnabled = true
                    if (ok) {
                        dialog.dismiss()
                        onConfirmed()
                    } else {
                        dialogBinding.tilConfirmPassword.error = "Mật khẩu không đúng"
                        dialogBinding.etConfirmPassword.text?.clear()
                    }
                }
            }
        }
        dialog.show()
    }
}
