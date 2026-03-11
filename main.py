import uvicorn
from config.server_config import app, SERVER_HOST, SERVER_PORT, FINAL_IP, PROD_URL
import app as routes


if __name__ == "__main__":
    print(f"[✓] To Audio Server is Running at {FINAL_IP}")
    print(f"[!] Access the APIs at {PROD_URL}\n")

    uvicorn.run(
        "main:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=True
    )
