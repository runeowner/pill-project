import os
import shutil

SOURCE_ROOT = "dataset/images"      
TARGET_ROOT = "dataset_classify"

CLASSES = [
    "29002", "34342", "37990", "39916", "40720", "40767", "40792",
    "40837", "40953", "40990", "40991", "41097", "41107", "41169",
    "41170", "41172", "41207", "41327", "41344"
]

def make_dirs():
    for split in ["train", "val"]:
        for cls in CLASSES:
            path = f"{TARGET_ROOT}/{split}/{cls}"
            os.makedirs(path, exist_ok=True)

def copy_from_yolo():
    for split in ["train", "val"]:
        split_path = f"{SOURCE_ROOT}/{split}"

        print(f"\n 처리 중: {split_path}")

        for cls in CLASSES:
            src_dir = f"{split_path}/{cls}"
            dst_dir = f"{TARGET_ROOT}/{split}/{cls}"

            if not os.path.isdir(src_dir):
                print(f"⚠️ 클래스 {cls}: YOLO 폴더 없음 → 스킵")
                continue

            images = [f for f in os.listdir(src_dir) if f.lower().endswith((".jpg", ".png"))]

            if len(images) == 0:
                print(f"⚠️ 클래스 {cls}: 이미지 없음 → 스킵")
                continue

            for img in images:
                shutil.copy(f"{src_dir}/{img}", f"{dst_dir}/{img}")

            print(f"✔ 클래스 {cls}: {len(images)}장 복사 완료")

if __name__ == "__main__":
    make_dirs()
    copy_from_yolo()
    print("\n dataset_classify 생성 완료!")
