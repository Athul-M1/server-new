from flask_mail import Message
from flask import current_app

def send_otp_email(mail, email, otp, purpose="registration"):
    """
    Sends an OTP email for registration or password reset
    """
    subject = "Verify Your Account - Truth Net"
    if purpose == "reset":
        subject = "Password Reset Request - Truth Net"

    msg = Message(
        subject=subject,
        recipients=[email],
        body=f"Your OTP for {purpose} is: {otp}. It will expire in 5 minutes."
    )

    # Generate OTP digit cells — first cell gets pink accent
    otp_digits = list(str(otp))
    otp_cells_html = ""
    for i, d in enumerate(otp_digits):
        border = "1px solid rgba(236,72,153,0.55)" if i == 0 else "1px solid rgba(255,255,255,0.10)"
        shadow = "0 0 14px rgba(236,72,153,0.18)" if i == 0 else "none"
        otp_cells_html += f"""
        <td style="
            width: 52px;
            height: 60px;
            border-radius: 12px;
            background: rgba(255,255,255,0.03);
            border: {border};
            box-shadow: {shadow};
            text-align: center;
            vertical-align: middle;
            font-family: 'Bebas Neue', 'Arial Black', cursive;
            font-size: 34px;
            letter-spacing: 0;
            color: #ffffff;
            padding: 0 8px;
        ">{d}</td>
        <td style="width: 10px;"></td>"""

    msg.html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TruthNet – Verify Your Email</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,900&display=swap');
  </style>
</head>
<body style="margin:0; padding:0; background-color:#08080f; font-family:'DM Sans',Arial,sans-serif; -webkit-font-smoothing:antialiased;">

  <!-- Outer wrapper -->
  <table width="100%" border="0" cellpadding="0" cellspacing="0" bgcolor="#08080f">
    <tr>
      <td align="center" style="padding: 48px 16px;">

        <!-- Inner column -->
        <table width="560" border="0" cellpadding="0" cellspacing="0" style="max-width:560px; width:100%;">

          <!-- ── LOGO ── -->
          <tr>
            <td align="center" style="padding-bottom: 40px;">
              <span style="
                font-family: 'DM Sans', Arial, sans-serif;
                font-weight: 900;
                font-style: italic;
                letter-spacing: -0.06em;
                font-size: 26px;
                text-transform: uppercase;
                color: #9ca3af;
              ">Truth <span style="color: rgba(236,72,153,0.65);">net</span></span>
            </td>
          </tr>

          <!-- ── CARD ── -->
          <tr>
            <td style="
              border-radius: 28px;
              border: 1px solid rgba(255,255,255,0.08);
              background-color: #0d0d18;
              padding: 48px 40px;
            ">

              <!-- Decorative top gradient bar -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td style="
                    height: 3px;
                    border-radius: 2px;
                    background: linear-gradient(90deg, #db2777 0%, #6366f1 100%);
                    margin-bottom: 40px;
                  "></td>
                </tr>
                <tr><td style="height: 36px;"></td></tr>
              </table>

              <!-- Shield icon -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td align="center" style="padding-bottom: 24px;">
                    <table border="0" cellpadding="0" cellspacing="0">
                      <tr>
                        <td style="
                          width: 56px;
                          height: 56px;
                          border-radius: 16px;
                          background: linear-gradient(135deg, rgba(219,39,119,0.2), rgba(99,102,241,0.2));
                          border: 1px solid rgba(255,255,255,0.10);
                          text-align: center;
                          vertical-align: middle;
                          padding: 0;
                        ">
                          <img src="https://img.icons8.com/ios/50/ec4899/security-shield-green.png"
                               width="28" height="28" alt="Shield"
                               style="display:block; margin: 14px auto;" />
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
              </table>

              <!-- Heading -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td align="center" style="padding-bottom: 10px;">
                    <span style="
                      font-family: 'DM Sans', Arial, sans-serif;
                      font-size: 26px;
                      font-weight: 700;
                      color: #ffffff;
                      letter-spacing: -0.02em;
                    ">Verify your email</span>
                  </td>
                </tr>
                <tr>
                  <td align="center" style="padding-bottom: 36px;">
                    <span style="
                      font-family: 'DM Sans', Arial, sans-serif;
                      font-size: 14px;
                      color: #9ca3af;
                      line-height: 1.6;
                    ">Use the one-time code below to confirm your identity<br/>and complete sign-in to your Truth Net account.</span>
                  </td>
                </tr>
              </table>

              <!-- OTP Label -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td align="center" style="padding-bottom: 14px;">
                    <span style="
                      font-family: 'DM Sans', Arial, sans-serif;
                      font-size: 11px;
                      font-weight: 500;
                      letter-spacing: 0.12em;
                      text-transform: uppercase;
                      color: #6b7280;
                    ">Your verification code</span>
                  </td>
                </tr>
              </table>

              <!-- OTP Box -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0" style="margin-bottom: 32px;">
                <tr>
                  <td style="
                    background-color: #0a0a12;
                    border: 1px solid rgba(255,255,255,0.07);
                    border-radius: 18px;
                    padding: 28px 20px;
                    text-align: center;
                  ">
                    <!-- OTP digit row -->
                    <table align="center" border="0" cellpadding="0" cellspacing="0" style="margin: 0 auto;">
                      <tr>
                        {otp_cells_html}
                        <!-- trailing spacer removed -->
                      </tr>
                    </table>

                    <!-- Expiry -->
                    <table width="100%" border="0" cellpadding="0" cellspacing="0">
                      <tr>
                        <td align="center" style="padding-top: 16px;">
                          <span style="font-size: 12px; color: #6b7280; font-family: 'DM Sans', Arial, sans-serif;">
                            Expires in <strong style="color: #ec4899; font-weight: 500;">5 minutes</strong>
                          </span>
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
              </table>


              <!-- Divider -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td style="border-top: 1px solid rgba(255,255,255,0.06); height: 1px; padding: 0; margin: 0;"></td>
                </tr>
                <tr><td style="height: 28px;"></td></tr>
              </table>

              <!-- Security Note -->
              <table width="100%" border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <!-- Warning icon cell -->
                  <td valign="top" style="width: 44px; padding-right: 12px;">
                    <table border="0" cellpadding="0" cellspacing="0">
                      <tr>
                        <td style="
                          width: 32px;
                          height: 32px;
                          border-radius: 10px;
                          background: rgba(236,72,153,0.08);
                          border: 1px solid rgba(236,72,153,0.15);
                          text-align: center;
                          vertical-align: middle;
                          font-size: 15px;
                          line-height: 32px;
                        ">⚠️</td>
                      </tr>
                    </table>
                  </td>
                  <!-- Text cell -->
                  <td valign="middle" style="
                    font-family: 'DM Sans', Arial, sans-serif;
                    font-size: 12.5px;
                    color: #6b7280;
                    line-height: 1.65;
                  ">
                    <strong style="color: #9ca3af; font-weight: 500;">Didn't request this?</strong>
                    If you didn't ask for a verification code, you can safely ignore this email.
                    Your account remains secure. Never share this code with anyone.
                  </td>
                </tr>
              </table>

            </td>
          </tr>
          <!-- END CARD -->

          <!-- ── FOOTER ── -->
          <tr>
            <td align="center" style="padding-top: 36px;">
              <table border="0" cellpadding="0" cellspacing="0">
                <tr>
                  <td align="center" style="padding-bottom: 10px;">
                    <span style="
                      font-family: 'DM Sans', Arial, sans-serif;
                      font-weight: 900;
                      font-style: italic;
                      letter-spacing: -0.06em;
                      font-size: 14px;
                      text-transform: uppercase;
                      color: #374151;
                    ">Truth <span style="color: rgba(236,72,153,0.30);">net</span></span>
                  </td>
                </tr>
                <tr>
                  <td align="center" style="font-family: 'DM Sans', Arial, sans-serif; font-size: 12px; color: #4b5563; line-height: 1.7;">
                    You're receiving this because a sign-in was attempted on your account.<br/>
                    <a href="#" style="color: rgba(236,72,153,0.65); text-decoration: none;">Unsubscribe</a>
                    &nbsp;·&nbsp;
                    <a href="#" style="color: rgba(236,72,153,0.65); text-decoration: none;">Privacy Policy</a>
                    &nbsp;·&nbsp;
                    <a href="#" style="color: rgba(236,72,153,0.65); text-decoration: none;">Help</a>
                  </td>
                </tr>
                <tr>
                  <td align="center" style="padding-top: 10px; font-family: 'DM Sans', Arial, sans-serif; font-size: 12px; color: #374151;">
                    © 2026 Truth Net. All rights reserved.
                  </td>
                </tr>
              </table>
            </td>
          </tr>

        </table>
        <!-- END inner column -->

      </td>
    </tr>
  </table>

</body>
</html>
    """

    try:
        mail.send(msg)
        return True, "Success"
    except Exception as e:
        print(f"Error sending email: {e}")
        return False, str(e)