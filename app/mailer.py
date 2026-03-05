import smtplib
import os
from email.message import EmailMessage
from email.utils import formataddr

# Şirket SMTP Ayarları
SMTP_SERVER = "10.5.176.16"
SMTP_PORT = 25
MY_EMAIL = "ahmet.atci@johnsonelectric.com"
MY_NAME = "Ahmet Atci"

def send_review_report(file_path, issues, sender_name=None):
    """
    Dosya yolu bilgisini metinden kaldıran, sadece tabloya odaklanan yeşil şeritli versiyon.
    """
    display_name = sender_name if sender_name else MY_NAME
    subject = f"Manual Code Review Assignment: {os.path.basename(file_path)}"
    
    # Calibri stilinde temiz tablo satırları
    rows = ""
    for i in issues:
        rows += f"""
        <tr style="border-bottom: 1px solid #eee;">
            <td style="padding: 15px; text-align: center; border: 1px solid #ddd; font-weight: bold;">{i.line_number}</td>
            <td style="padding: 15px; border: 1px solid #ddd; color: #0056b3;">{i.rule_id}</td>
            <td style="padding: 15px; border: 1px solid #ddd; color: {'#dc3545' if i.severity == 'High' else '#ffc107'}; font-weight: bold;">
                {i.severity.upper()}
            </td>
            <td style="padding: 15px; border: 1px solid #ddd;">{i.description}</td>
        </tr>
        """

    html_body = f"""
    <html>
      <body style="font-family: Calibri, sans-serif; font-size: 14px; color: #333; line-height: 1.5;">
        
        <div style="background-color: #f8f9fa; border-left: 5px solid #28a745; padding: 15px; margin-bottom: 20px;">
            <h2 style="color: #212529; margin: 0;">Manual Code Review Assignment</h2>
        </div>
        
        <p>Merhaba,</p>
        <p>Sistem tarafından size atanmış yeni <b>Code Review (Kod İnceleme)</b> kısımları bulunmaktadır.</p>

        <table style="width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 13px;">
          <thead>
            <tr style="background-color: #f2f2f2; text-align: center;">
              <th style="padding: 12px; border: 1px solid #ddd; width: 10%;">SATIR</th>
              <th style="padding: 12px; border: 1px solid #ddd; width: 30%;">KATEGORİ</th>
              <th style="padding: 12px; border: 1px solid #ddd; width: 20%;">ÖNEM</th>
              <th style="padding: 12px; border: 1px solid #ddd; width: 40%;">AÇIKLAMA</th>
            </tr>
          </thead>
          <tbody>
            {rows}
          </tbody>
        </table>

        <p style="margin-top: 25px;">Lütfen ilgili dosyaları kontrol ederek inceleme sürecini başlatınız. İnceleme sırasında MISRA ve HIS standartlarına uyumun kontrol edilmesi beklenmektedir.</p>

        <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
        
        <p style="font-size: 12px; color: #777;">
            Bu mail otomatik bir bilgilendirme servisidir.<br>
            <b>Gönderen:</b> {display_name} ({MY_EMAIL})
        </p>
      </body>
    </html>
    """

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((display_name, MY_EMAIL))
    msg["To"] = MY_EMAIL
    msg.add_alternative(html_body, subtype="html")

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.send_message(msg)
            return True
    except Exception as e:
        print(f"⚠️ SMTP Hatası: {e}")
        return False