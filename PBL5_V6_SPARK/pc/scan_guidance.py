"""Pure scan guidance/consensus. Directions refer to the displayed mirror view.
Palm visibility is a cue, never proof of hand ownership/product grasp or read success.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Hint:
    code:str
    text:str

@dataclass(frozen=True)
class Observation:
    hands:tuple=()
    barcode_boxes:tuple=()
    readings:frozenset=frozenset()
    hand_available:bool=True
    brightness:float|None=None
    sharpness:float|None=None
    mirrored:bool=True


def direction(box, mirrored):
    x=(box[0]+box[2])/2;y=(box[1]+box[3])/2
    if mirrored:x=1-x
    if x<.35:return Hint('move_right','Dịch sản phẩm sang phải một chút.')
    if x>.65:return Hint('move_left','Dịch sản phẩm sang trái một chút.')
    if y<.30:return Hint('move_down','Hạ sản phẩm xuống một chút.')
    if y>.70:return Hint('move_up','Nâng sản phẩm lên một chút.')
    return None


def choose_hint(o:Observation):
    if len(o.readings)>1:return Hint('multiple_codes','Có nhiều mã trong hình. Chỉ đưa một sản phẩm vào camera.')
    if o.readings:return Hint('hold_code','Đang kiểm tra mã vạch. Giữ yên sản phẩm.')
    if o.brightness is not None and o.brightness<35:
        return Hint('dark','Hình quá tối. Cần thêm ánh sáng cho sản phẩm.')
    if o.barcode_boxes:
        box=max(o.barcode_boxes,key=lambda b:(b[2]-b[0])*(b[3]-b[1]))
        hint=direction(box,o.mirrored)
        if hint:return hint
        if box[0]<.025 or box[1]<.025 or box[2]>.975 or box[3]>.975:
            return Hint('clipped','Vùng mã sát mép hình. Đưa sản phẩm ra xa camera một chút.')
        if max(box[2]-box[0],box[3]-box[1])<.20:
            return Hint('small_barcode','Vùng mã còn nhỏ. Đưa sản phẩm gần camera hơn một chút.')
        if o.sharpness is not None and o.sharpness<35:
            return Hint('blur','Hình chưa rõ. Giữ yên để camera lấy nét.')
        return Hint('barcode_region','Đã thấy vùng nghi là mã vạch, chưa đọc được mã. Giữ yên và xoay nhẹ sản phẩm.')
    if not o.hand_available:
        return Hint('hand_unavailable','Bộ nhận diện tay chưa sẵn sàng. Chưa thể hướng dẫn vị trí tay.')
    if len(o.hands)>1:return Hint('multiple_hands','Thấy nhiều tay trong hình. Chỉ đưa tay cầm một sản phẩm vào vùng giữa.')
    if not o.hands:return Hint('no_hand','Chưa thấy bàn tay. Đưa tay cầm sản phẩm vào giữa khung camera.')
    hint=direction(o.hands[0],o.mirrored)
    if hint:return hint
    return Hint('hand_center','Đã thấy bàn tay ở giữa hình, chưa thấy mã vạch. Xoay sản phẩm chậm để tìm mặt có mã.')

class ScanAssistant:
    def __init__(self):self.reset()
    def reset(self):
        self.identity=None;self.candidate=None;self.count=0;self.first=0;self.last_seen=0
        self.announced=None;self.last_hint=None;self.pending_hint=None;self.hint_since=0;self.last_spoken=-100
    def update(self,o:Observation,now,identity):
        if identity!=self.identity:self.reset();self.identity=identity
        if identity is None:return set(),None
        reading=next(iter(o.readings)) if len(o.readings)==1 else None
        if reading:
            if reading!=self.candidate or now-self.last_seen>.8:
                self.candidate=reading;self.count=0;self.first=now
            self.count+=1;self.last_seen=now
        else:
            self.candidate=None;self.count=0
            if now-self.last_seen>2:self.announced=None
        confirmed=set()
        if reading and self.count>=3 and now-self.first>=.20:
            confirmed.add(reading)
            if self.announced!=reading:
                self.announced=reading
                self.last_spoken=now;self.last_hint='decoded'
                return confirmed,Hint('decoded','Đã đọc được mã vạch. Đang tra thông tin sản phẩm.')
            return confirmed,None
        hint=choose_hint(o)
        if hint.code!=self.pending_hint:
            self.pending_hint=hint.code;self.hint_since=now
        # Stable observation, bounded cadence. Never queue per-frame instructions.
        if now-self.hint_since>=.6 and now-self.last_spoken>=3.5 and hint.code!=self.last_hint:
            self.last_hint=hint.code;self.last_spoken=now
            return confirmed,hint
        return confirmed,None
