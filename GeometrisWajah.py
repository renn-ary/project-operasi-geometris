import cv2
import numpy as np

# 1. LOAD IMAGE (6720x4480)
img = cv2.imread('wajah.jpg')

# Variabel Global untuk Mouse Crop
ref_point = []
cropping = False
roi_img = None

def mouse_crop(event, x, y, flags, param):
    global ref_point, cropping, roi_img
    display_img = param[0]
    ratio = param[1]

    if event == cv2.EVENT_LBUTTONDOWN:
        ref_point = [(x, y)]
        cropping = True

    elif event == cv2.EVENT_MOUSEMOVE:
        if cropping:
            temp = display_img.copy()
            cv2.rectangle(temp, ref_point[0], (x, y), (0, 255, 0), 2)
            cv2.imshow("1. SELEKSI CROP (MOUSE)", temp)

    elif event == cv2.EVENT_LBUTTONUP:
        ref_point.append((x, y))
        cropping = False
        cv2.rectangle(display_img, ref_point[0], (x, y), (0, 255, 0), 2)
        
        # Hitung koordinat asli
        x1, y1 = int(ref_point[0][0]/ratio), int(ref_point[0][1]/ratio)
        x2, y2 = int(ref_point[1][0]/ratio), int(ref_point[1][1]/ratio)
        
        # Sort agar tidak error jika tarik terbalik
        start_x, end_x = sorted([x1, x2])
        start_y, end_y = sorted([y1, y2])
        
        roi_img = img[start_y:end_y, start_x:end_x]
        if roi_img.size > 0:
            print(f"✅ Area Terpilih: {roi_img.shape[1]}x{roi_img.shape[0]} px. Cek Jendela Dashboard!")

def nothing(x):
    pass

def main():
    global roi_img
    if img is None:
        print("❌ File tidak ditemukan!")
        return

    h_orig, w_orig = img.shape[:2]
    display_w = 800
    ratio = display_w / float(w_orig)
    display_h = int(h_orig * ratio)
    
    clone = cv2.resize(img, (display_w, display_h))
    
    # Jendela Utama Seleksi
    cv2.namedWindow("1. SELEKSI CROP (MOUSE)")
    cv2.setMouseCallback("1. SELEKSI CROP (MOUSE)", mouse_crop, [clone, ratio])
    
    # Jendela Dashboard Photoshop
    cv2.namedWindow("2. DASHBOARD PHOTOSHOP", cv2.WINDOW_NORMAL)
    cv2.createTrackbar('RESIZE (%)', "2. DASHBOARD PHOTOSHOP", 100, 200, nothing)
    cv2.createTrackbar('ROTATE (Deg)', "2. DASHBOARD PHOTOSHOP", 0, 360, nothing)

    print("📸 INSTRUKSI:")
    print("1. Tarik Mouse di jendela 'SELEKSI CROP' untuk memilih area wajah.")
    print("2. Gunakan Slider di jendela 'DASHBOARD' untuk Resize & Rotate area tersebut.")
    print("3. Tekan 'R' untuk Reset Seleksi, 'Q' untuk Keluar.")

    while True:
        cv2.imshow("1. SELEKSI CROP (MOUSE)", clone)
        
        # Jika user sudah memilih area (ROI)
        if roi_img is not None and roi_img.size > 0:
            # Ambil nilai slider
            s_val = max(1, cv2.getTrackbarPos('RESIZE (%)', "2. DASHBOARD PHOTOSHOP")) / 100.0
            angle = cv2.getTrackbarPos('ROTATE (Deg)', "2. DASHBOARD PHOTOSHOP")
            
            # --- PROSES RESIZE ---
            h_roi, w_roi = roi_img.shape[:2]
            new_w, new_h = int(w_roi * s_val), int(h_roi * s_val)
            res_img = cv2.resize(roi_img, (new_w, new_h), interpolation=cv2.INTER_AREA)
            
            # --- PROSES ROTATE ---
            center = (new_w // 2, new_h // 2)
            matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated_img = cv2.warpAffine(res_img, matrix, (new_w, new_h))
            
            # Tampilkan Hasil Final (seperti Photoshop Preview)
            cv2.imshow("2. DASHBOARD PHOTOSHOP", rotated_img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("r"):
            roi_img = None
            clone = cv2.resize(img, (display_w, display_h))
            cv2.setMouseCallback("1. SELEKSI CROP (MOUSE)", mouse_crop, [clone, ratio])
            print("🔄 Reset Berhasil.")
        elif key == ord("q"):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()