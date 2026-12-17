from pydantic import BaseModel, EmailStr, Field


class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, description="Имя клиента")
    email: EmailStr = Field(..., description="Электронная почта")
    phone: str = Field(..., description="Телефон")
    segment: str = Field(
        default="Standard",
        description="Сегмент: Standard, VIP, Premium"
    )


class CustomerCreate(CustomerBase):
    pass


class Customer(CustomerBase):
    id: int = Field(..., description="Уникальный идентификатор")