from django.conf import settings


def send_otp_sms(phone_number: str, code: str) -> None:
    """
    Send an OTP code to the given phone number.

    Replace the body of this function with your SMS provider SDK.
    Example providers: Kavenegar, Twilio, Melipayamak.

    Settings to add to settings.py:
        SMS_API_KEY = 'your-api-key'
        SMS_SENDER = 'your-sender-number'
    """
    # --- Kavenegar example (uncomment and install kavenegar package) ---
    # from kavenegar import KavenegarAPI, APIException, HTTPException
    # try:
    #     api = KavenegarAPI(settings.SMS_API_KEY)
    #     params = {
    #         'sender': settings.SMS_SENDER,
    #         'receptor': phone_number,
    #         'message': f'Your verification code is: {code}',
    #     }
    #     api.sms_send(params)
    # except (APIException, HTTPException) as e:
    #     raise RuntimeError(f'SMS sending failed: {e}')

    # --- Development fallback: print to console ---
    print(f'[OTP] Sending code {code} to {phone_number}')
