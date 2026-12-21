"use client";

import { useState, type CSSProperties, type KeyboardEvent } from "react";
import { Layers3, PieChart, Sparkles, Users, Wallet, type LucideIcon } from "lucide-react";
import styles from "./landing.module.css";

type Feature = { title: string; description: string };
type FunctionGroup = { title: string; hue: number; icon: LucideIcon; features: Feature[] };

const groups: FunctionGroup[] = [
  {
    title: "Quản lý dòng tiền",
    hue: 250,
    icon: Wallet,
    features: [
      { title: "Ví và tài khoản", description: "Tiền mặt, ngân hàng, ví điện tử, thẻ" },
      { title: "Thu chi và danh mục", description: "Lọc, vị trí, ảnh, ghi chú" },
      { title: "Chuyển tiền", description: "Giữa các tài khoản, xem trước số nhận" },
      { title: "Tỷ giá", description: "Quy đổi ngoại tệ khi chuyển" },
    ],
  },
  {
    title: "Lên kế hoạch",
    hue: 355,
    icon: PieChart,
    features: [
      { title: "Ngân sách", description: "Hạn mức theo kỳ, đặt lại kỳ" },
      { title: "Giao dịch định kỳ", description: "Hằng ngày đến hằng năm" },
      { title: "Báo cáo tài chính", description: "Dòng tiền, cơ cấu, 50/30/20" },
      { title: "Thông báo", description: "Hơn 20 loại, đọc tất cả một chạm" },
    ],
  },
  {
    title: "Tài chính cùng nhau",
    hue: 160,
    icon: Users,
    features: [
      { title: "Ví chung", description: "Chủ ví, chỉnh sửa, chỉ xem" },
      { title: "Chia tiền", description: "Phiên chia, đồng ý, chốt" },
      { title: "Vay và cho vay", description: "Nhắc nợ, ghi từng lần trả" },
      { title: "Bạn bè", description: "Lời mời, chặn, bỏ chặn" },
    ],
  },
  {
    title: "Trợ lý thông minh",
    hue: 290,
    icon: Sparkles,
    features: [
      { title: "Trợ lý AI", description: "Nhập bằng văn bản, hỏi đáp chi tiêu" },
      { title: "Ảnh và giọng nói", description: "Quét hóa đơn, nói là ghi" },
      { title: "Phân tích chi tiêu", description: "Tiến độ, cảnh báo, lời khuyên" },
      { title: "Linh vật AI", description: "7 bậc theo tài sản ròng" },
    ],
  },
  {
    title: "Kết nối và quản trị",
    hue: 65,
    icon: Layers3,
    features: [
      { title: "Bảng tin", description: "Giao dịch bạn bè chia sẻ, 8 cảm xúc" },
      { title: "Tin nhắn", description: "Trực tiếp, thu hồi, cảm xúc" },
      { title: "Đăng nhập và thiết lập", description: "Tài khoản, Google, vài bước đầu" },
      { title: "Hồ sơ", description: "Thông tin và quyền riêng tư" },
      { title: "Bảo mật", description: "Khóa PIN, kiểm tra quyền ở máy chủ" },
      { title: "Cổng quản trị", description: "Người dùng, danh mục, linh vật, nhật ký" },
    ],
  },
];

export default function FunctionPanels() {
  const [activeIndex, setActiveIndex] = useState(0);

  const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>, index: number) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      setActiveIndex(index);
    }
  };

  return (
    <div className={styles.functionPanels} data-module-panels>
      {groups.map(({ title, hue, icon: Icon, features }, index) => {
        const isActive = index === activeIndex;

        return (
          <div
            key={title}
            className={`${styles.functionPanel} ${isActive ? styles.functionPanelActive : ""}`}
            style={{ "--panel-hue": hue } as CSSProperties}
            role="button"
            tabIndex={0}
            aria-label={title}
            aria-expanded={isActive}
            aria-controls={`function-group-${index}`}
            onClick={() => setActiveIndex(index)}
            onKeyDown={(event) => handleKeyDown(event, index)}
            onMouseEnter={() => {
              if (window.matchMedia("(hover: hover)").matches) setActiveIndex(index);
            }}
          >
            <span className={styles.functionIcon}><Icon size={24} strokeWidth={1.8} /></span>
            <span className={styles.functionVerticalTitle}>{title}</span>
            <span className={styles.functionNumber}>0{index + 1}</span>
            <div className={styles.functionDetails} id={`function-group-${index}`} aria-hidden={!isActive}>
              <h3>{title}</h3>
              <div className={styles.functionFeatures}>
                {features.map(({ title: featureTitle, description }) => (
                  <div key={featureTitle}><b>{featureTitle}</b><span>{description}</span></div>
                ))}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
