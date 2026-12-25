#encoding:gbk
import pandas as pd
import talib
import datetime


HUICHE = 16 < datetime.datetime.now().hour or datetime.datetime.now().hour < 6
START_DATE = datetime.datetime.now() - datetime.timedelta(days=20 if HUICHE else 5)

def init(ContextInfo):
	ContextInfo.trade_code_set={}
	ContextInfo.set_universe(list(ContextInfo.trade_code_set))
	ContextInfo.accID = '00000000'
	ContextInfo.Account = AcountQMT(ContextInfo)
	ContextInfo.xg_selection = []
	ContextInfo.is_stopcode = {}
	#t = init_selection(ContextInfo)
	
def is_stopcode(ContextInfo, stockcode:str):
	if stockcode not in ContextInfo.is_stopcode: 
		ContextInfo.is_stopcode[stockcode] = ContextInfo.is_suspended_stock(stockcode)
	return ContextInfo.is_stopcode[stockcode]

def make_30m(data:pd.DataFrame, t="30min"):
	"30min W"
	data.index = pd.to_datetime(data.index, format="%Y%m%d %H:%M:%S")
	data = data.sort_index()
	resampler = data.resample(t,closed="right",label="right")
	return pd.concat(
			[resampler["high"].max().rename("high"),
			 resampler["low"].min().rename("low"),
			 resampler["close"].last().rename("close")],axis=1).dropna(subset=["close"])

def handlebar(ContextInfo):
	if not ContextInfo.is_new_bar(): return
	datehm = datetime.datetime.fromtimestamp(ContextInfo.get_bar_timetag(ContextInfo.barpos)/1000)
	if datehm < START_DATE: return	# 避免实盘初始化过长
	barmin = datehm.strftime("%Y%m%d%H%M")
	aholds = ContextInfo.Account.get_holds()
	ContextInfo.trade_code_set.update(aholds)
	if datehm.time() > datetime.time(14,40) and not ContextInfo.xg_selection: 
		ContextInfo.xg_selection = []#init_selection(ContextInfo)
		ContextInfo.trade_code_set.update(ContextInfo.xg_selection)
	stockcode_list = list(ContextInfo.trade_code_set)
	m05_kdata = ContextInfo.get_market_data(['high','low','close'], stock_code=stockcode_list, period="5m" , count=400)
	d01_kdict = ContextInfo.get_market_data(['high','low','close'], stock_code=stockcode_list, period="1d" , count=100)
	for stockcode in stockcode_list:
		if is_stopcode(ContextInfo, stockcode): continue
		m05_stockdata = m05_kdata[stockcode]
		d01_stockdata = d01_kdict[stockcode]
		w01_stockdata = make_30m(d01_stockdata, "W")
		ZDFD = d01_stockdata["close"].pct_change().iloc[-1] * 100
		HCFD = (max(d01_stockdata["close"].iloc[-2], d01_stockdata["high"].iloc[-1]) - d01_stockdata["close"].iloc[-1])/d01_stockdata["close"].iloc[-1] *100
		LIAM = CLIA0(m05_stockdata)
		LIAD = CLIA0(d01_stockdata)
		LIAW = CLIA0(w01_stockdata)
		m_sel_condition = LIAM.tail(1)["S2"].values[0] and datehm.time() >= datetime.time(9,40)
		m_buy_condition = LIAM.tail(1)["B2"].values[0] and datehm.time() >= datetime.time(9,30) and ZDFD <= 5
		d_buy_condition = LIAD.tail(1)["B2"].values[0]
		d_sel_condition = LIAD.tail(1)["S2"].values[0]
		w_buy_condition = LIAW.tail(1)["B2"].values[0]
		print(f"--[{barmin}] [{stockcode}] m_buy_condition={m_buy_condition} m_sel_condition={m_sel_condition} {HCFD:.2f}%")
		if HCFD > 1.5: 
			ContextInfo.Account.sell(stockcode, half=False if HCFD > 1.5 else True)
		if d_sel_condition: 
			ContextInfo.Account.sell(stockcode, half=False if HCFD > 1.5 else True)
		elif m_buy_condition and d_buy_condition and w_buy_condition:
			if ZDFD <= 3 and aholds.get(stockcode, {"投仓资金":0})["投仓资金"] <= ContextInfo.max_hold_money:
				BUY_MONEY = LIAM["close"].iloc[-1] * 100
				enable_money = ContextInfo.Account.get_enable_money()
				if enable_money < BUY_MONEY: 
					print(f"[{stockcode}]可用资金不足 {enable_money} < {BUY_MONEY} 无法买入")
				else:
					if BUY_MONEY < 12000 and enable_money > 12000: BUY_MONEY = 12000
					ContextInfo.Account.buy(stockcode, BUY_MONEY)
	for code, data in ContextInfo.Account.get_holds().items():
		print(f"--[{barmin}] HC={HUICHE} {code} {data}")

def init_selection(ContextInfo, stock_list:list=[]):
	print("init_selection ... ")
	step = 20
	init_t = time.time()
	selection = []
	code_list = []
	for code, data in ContextInfo.get_full_tick(stock_list or get_stock_list()).items():
		today_h = data["high"]
		today_c = data["lastPrice"]
		ysday_c = data["lastClose"]
		ZDFD = (today_c - ysday_c)/ysday_c*100
		HCFD = (today_h - today_c)/today_c*100
		if 1< ZDFD <4 and HCFD*2 < ZDFD and HCFD<1:
			code_list.append(code)
	for i in range(0, len(code_list), step):
		mkdict = ContextInfo.get_market_data(['high','low','close'], stock_code=code_list[i:i+step], period="1d", count=100)
		if mkdict.major_axis.size == 0: continue
		for stockcode in mkdict.items:
			d01_stockdata = mkdict[stockcode]
			w01_stockdata = make_30m(d01_stockdata, "W")
			LIAD = CLIA0(d01_stockdata)
			LIAW = CLIA0(w01_stockdata)
			if LIAW["XG"].iloc[-1] and LIAD["XG"].iloc[-1] :
				selection.append(stockcode)
	print(f"init_selection TT={time.time()-init_t:.4f}s selection={len(selection)} {selection[:10]}")
	return selection

def get_stock_list(sector="创业板"):
	"获取成分股列表"
	return get_stock_list_in_sector(sector)

class AcountQMT:

	def __init__(self, ContextInfo, init_money:float=100000):
		self.ContextInfo = ContextInfo
		self.ContextInfo.account_type = 'STOCK'
		self.ContextInfo.set_account(ContextInfo.accID)
		self.ContextInfo.capital=init_money
		self.ContextInfo.max_hold_money = 40000

	def buy(self, stock_code:str, money:int=10000, price:float=None):
		if money <= 0: return None
		print(f"[{stock_code}]计划买入出 {money}")
		if price is None:
			return passorder(23, 1102, self.ContextInfo.accID, stock_code, 5, 0,      money, "", 1, "", self.ContextInfo)
		else:
			return passorder(23, 1102, self.ContextInfo.accID, stock_code, 11, price, money, "", 1, "", self.ContextInfo)

	def sell(self, stock_code:str, count=None, price:float=None, half=False):
		"默认全部卖出 half表示卖一半,最小卖10000元"
		stock_info = self.get_holds().get(stock_code, dict())
		enable_count = stock_info.get("可卖数量", 0)
		enable_money = stock_info.get("可卖资金", 0)
		if enable_count <= 0:
			return None
		if count and count < enable_count:
			enable_count = count	# 按规定数量卖出
		if half and enable_count > 100 and enable_money > 12000:
			enable_count = enable_count//200*100
		print(f"[{stock_code}]计划全部卖出")
		if price is None:
			return passorder(24, 1101, self.ContextInfo.accID, stock_code, 46, 0,      enable_count, "", 1, "", self.ContextInfo)
		else:						# 按规定价格卖出
			return passorder(24, 1101, self.ContextInfo.accID, stock_code, 11, price, enable_count, "", 1, "", self.ContextInfo)
	
	def get_enable_money(self):
		"可用资金"
		acct_info = get_trade_detail_data(self.ContextInfo.accID, self.ContextInfo.account_type, 'account')
		for i in acct_info:
			return i.m_dAvailable
		return 0

	def get_holds(self):
		"持仓明细"
		position_list = get_trade_detail_data(self.ContextInfo.accID, self.ContextInfo.account_type, 'POSITION')
		holds = dict()
		if position_list: 
			for pos in position_list:
				holds[f"{pos.m_strInstrumentID}.SZ"] = {"名称":pos.m_strInstrumentName, 
				"可卖数量":pos.m_nCanUseVolume, 
				"可卖资金":pos.m_nCanUseVolume*pos.m_dSettlementPrice,
				"盈亏":pos.m_dFloatProfit, 
				"锁仓数量":pos.m_nVolume-pos.m_nCanUseVolume, 
				"成本价格":pos.m_dOpenPrice, 
				"当前价格":pos.m_dSettlementPrice,
				"投仓资金":pos.m_nVolume*pos.m_dOpenPrice
				}
		return holds 

def CLIA0(df: pd.DataFrame, M2=2, M5=5) -> pd.DataFrame:
	"""一次状态机"""
	if "close" in df.columns:C,H,L = df["close"],df["high"],df["low"]
	else:					   C,H,L = df["Close"],df["High"],df["Low"]
	MAB, MAS, _ = talib.MACD(C.values,fastperiod=5,slowperiod=10,signalperiod=5)
	MAB = pd.Series(MAB, index=C.index)
	MAS = pd.Series(MAS, index=C.index)
	W1 = (2 * C + H + L) / 4
	W2 = W1.ewm(span=4, adjust=False).mean()
	W3 = W2.ewm(span=4, adjust=False).mean()
	W4 = W3.ewm(span=4, adjust=False).mean()
	S0 = W4.pct_change() * 100
	DS = S0.diff()
	MA2 = C.rolling(M2).mean()
	MA5 = C.rolling(M5).mean()
	BBI = (C.rolling(2).mean() + C.rolling(4).mean() + C.rolling(8).mean() + C.rolling(16).mean()) / 4
	B2 = (C > BBI) & (MA2 > MA2.shift(1))
	S2 = ((BBI > C) & (MAS >= MAB)) | ((H-C)/H >= 0.015)
	out = df.copy()
	out["B2"] = (C>BBI)
	out["S2"] = (C<BBI)
	out["XG"] = (C>BBI)
	return out