from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import base64
from Crypto import Random
import os

if not (os.path.exists('private.pem') and os.path.exists('public.pem')):
    print("private key is not detected, generating now")
    random_generator = Random.new().read
    rsa = RSA.generate(1024, random_generator)
    with open('private.pem', 'wb') as f:
        f.write(rsa.exportKey())
    with open('public.pem', 'wb') as f:
        f.write(rsa.publickey().exportKey())
    print("already generated new keypairs")

def generate_keys():
    """生成密钥对并保存到文件"""
    random_generator = Random.new().read
    rsa = RSA.generate(1024, random_generator)

    # 保存私钥
    with open('private.pem', 'wb') as f:
        f.write(rsa.exportKey())

    # 保存公钥
    with open('public.pem', 'wb') as f:
        f.write(rsa.publickey().exportKey())

def encrypt(message):
    """使用公钥加密"""
    with open('public.pem', 'rb') as f:
        key = f.read()
        rsakey = RSA.importKey(key)
        cipher = PKCS1_v1_5.new(rsakey)
        cipher_text = base64.b64encode(
            cipher.encrypt(message.encode('utf-8'))
        ).decode('utf-8')
        return cipher_text

def decrypt(cipher_text):
    """使用私钥解密"""
    with open('private.pem', 'rb') as f:
        key = f.read()
        rsakey = RSA.importKey(key)
        cipher = PKCS1_v1_5.new(rsakey)
        text = cipher.decrypt(
            base64.b64decode(cipher_text.encode('utf-8')), 
            "ERROR"
        ).decode('utf-8')
        return text

if __name__ == '__main__':
    # 首次运行生成密钥（如果文件不存在）
    if not (os.path.exists('private.pem') and os.path.exists('public.pem')):
        generate_keys()
        print("already generated new keypairs")

    # 测试加密解密
    test_msg = "this is a test message"
    print(f"\noriginal: {test_msg}")

    encrypted = encrypt(test_msg)
    print(f"\nencrypted: {encrypted}")

    decrypted = decrypt(encrypted)
    print(f"\ndecrypted: {decrypted}")

    # 验证结果
    print("\noutcome:", "succeed" if test_msg == decrypted else "fail")