import os
import resend
from dotenv import load_dotenv
from resend.exceptions import ResendError

load_dotenv()
resend.api_key = os.environ["RESEND_API_KEY"]



def delivery_email(name, to_address, otp):
    standard_params: resend.Emails.SendParams = {
        "from": "BluSend Mail Service <services@mail.blusend.tech>",
        "to": [to_address],
        "subject": f"Mail Coming! {name}",
        "html": f'''
            <strong>Mail coming!</strong>
            <p>Please use the following one-time password to authenticate on the BluSend robot:</p>
            <p>{otp}</p>
        ''',
    }
    try:
        resend.Emails.send(standard_params)
    except ResendError as error:
        raise Exception(f'''
            Failed to send email to address {to_address}
            Error Details: {error}
            ''')

def collection_email(name, to_address, otp):
    standard_params: resend.Emails.SendParams = {
        "from": "BluSend Mail Service <services@mail.blusend.tech>",
        "to": [to_address],
        "subject": f"Ready to collect your Parcel",
        "html": f'''
            <strong>Ready to Collect</strong>
            <p>Hello {name}, a BluSend robot is ready to collect your parcel/letter now.</p>
            <p>Please use the following one-time password to authenticate on the BluSend robot:</p>
            <p>{otp}</p>
        ''',
    }
    try:
        resend.Emails.send(standard_params)
    except ResendError as error:
        raise Exception(f'''
            Failed to send email to address {to_address}
            Error Details: {error}
            ''')
