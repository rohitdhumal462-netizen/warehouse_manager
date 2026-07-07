export interface ProductOrder {
  id: string;
  productName: string;
  quantity: number;
  address?: string;
  createdAt?: string;
  customerName?: string | null;
  orderId?: string;
  phone?: number | string;
  status?: string | null;
  telegramUserId?: number;
  [key: string]: any;
}
