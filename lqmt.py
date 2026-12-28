#encoding:gbk
"""
#Designer: "guangsong.M.liya"
#Email: yllmf165@qq.com
#Copyright (c) 2027 guangsong.M.liya All rights reserved.
#MIT
"""
import pandas as pd
import talib
import datetime

MAX_HOLD_STOCKS = 2
START_DATE = datetime.datetime(2026,12,10)
HUICHE = 16 < datetime.datetime.now().hour or datetime.datetime.now().hour < 6

def init(ContextInfo):
	ContextInfo.trade_code_set={'3000073.SZ','300909.SZ'}
	ContextInfo.set_universe(list(ContextInfo.trade_code_set))
	ContextInfo.accID = '55200000'
	ContextInfo.Account = AcountQMT(ContextInfo)
	ContextInfo.xg_selection = []
	ContextInfo.st_selection = ['301487.SZ', '301393.SZ']

def handlebar(ContextInfo):
	if not ContextInfo.is_new_bar(): return
	datehm = datetime.datetime.fromtimestamp(ContextInfo.get_bar_timetag(ContextInfo.barpos)/1000)
	if datehm < START_DATE: return	# 避免实盘初始化过长
	barmin = datehm.strftime("%Y%m%d%H%M")
	aholds = ContextInfo.Account.get_holds()
	ContextInfo.trade_code_set.update(aholds)
	if datehm.time() < datetime.time(14,30) and ContextInfo.xg_selection:
		ContextInfo.xg_selection.clear()
	if datehm.time() > datetime.time(14,30) and not ContextInfo.xg_selection: 
		ContextInfo.xg_selection = init_selection(ContextInfo)
		ContextInfo.trade_code_set.update(ContextInfo.xg_selection)
	stocklist = list(ContextInfo.trade_code_set)
	dkdict = get_stockdata(ContextInfo, stock_code=stocklist, period="30m" , count=300)
	for stockcode,stockdata in dkdict.items():
		MZDF = (stockdata["close"].iloc[-1]-stockdata["close"].iloc[-2])/stockdata["close"].iloc[-2] * 100
		stockdata = make_30m(stockdata, "1D")
		CLOS = float(stockdata["close"].iloc[-1])
		HCFD = (max(stockdata["close"].iloc[-2], stockdata["high"].iloc[-1]) - CLOS)/CLOS * 100
		DZDF = stockdata["close"].pct_change().iloc[-1] * 100
		LIAD = CompleteneLIA0(stockdata)
		d_buy_condition = LIAD.tail(1)["B2"].values[0] and datehm.time() >= datetime.time(14,30) and DZDF <= 5
		d_sel_condition = LIAD.tail(1)["S2"].values[0]
		if d_sel_condition:
			ContextInfo.Account.sell(stockcode, half=True if HCFD < 2 else False)
		elif d_buy_condition:
			if stockcode in ContextInfo.st_selection: continue
			if aholds.get(stockcode, {"投仓资金":0})["投仓资金"] <= ContextInfo.max_hold_money:
				BUY_MONEY = CLOS * 100
				enable_money = ContextInfo.Account.get_enable_money()
				if enable_money < BUY_MONEY: 
					print(f"[{stockcode}]可用资金不足 {enable_money} < {BUY_MONEY} 无法买入")
				else:
					if BUY_MONEY < 12000 and enable_money > 12000: BUY_MONEY = 12000
					ContextInfo.Account.buy(stockcode, BUY_MONEY)
	aholds = ContextInfo.Account.get_holds()
	for stockcode in get_weak_holds(aholds):
		print(f"[{barmin}] 持仓精简清仓 {stockcode} 收益 {hold_profit_rate(aholds[stockcode]):.2%}")
		ContextInfo.Account.sell(stockcode)
	m_conut = ContextInfo.Account.get_enable_money()
	for code, data in ContextInfo.Account.get_holds().items():
		m_conut += data["浮动资金"]
		print(f"--[{barmin}] {code} {data}")
	print(f"money {m_conut:.2f}")

def hold_profit_rate(info:dict) -> float:
	"持仓收益率，成本为0时按0收益处理"
	cost = info.get("投仓资金", 0)
	if cost <= 0: return 0.0
	return (info.get("浮动资金", 0) - cost) / cost

def get_weak_holds(aholds:dict, max_hold:int=MAX_HOLD_STOCKS) -> set:
	"持仓标的数超过 max_hold 时，按收益率保留前 max_hold 只，返回需清仓的代码"
	if len(aholds) <= max_hold: return set()
	ranked = sorted(aholds, key=lambda code: (
		hold_profit_rate(aholds[code]), aholds[code].get("盈亏", 0), code), reverse=True)
	return set(ranked[max_hold:])

def plot(ContextInfo, CLOS, buy=False):
	if buy:
		ContextInfo.paint('B',CLOS,-1,2,'red')
		ContextInfo.draw_text(True,CLOS,'B')
	else:
		ContextInfo.paint('S',CLOS,-1,2,'green')
		ContextInfo.draw_text(True,CLOS,'S')

def get_stockdata(ContextInfo, stock_code:list, period="3m", count=600):
	mkdict = ContextInfo.get_market_data(['high','low','close'], stock_code=stock_code, period=period, count=count)
	if len(stock_code) == 1:
		return {stock_code[0]:mkdict}
	else:
		return {stockcode:mkdict[stockcode] for stockcode in mkdict.items}

def init_selection(ContextInfo, stock_list:list=[]):
	print("init_selection ... ")
	if not stock_list: stock_list = list({stock for sector in ["399276.SZ"] for stock in (ContextInfo.get_stock_list_in_sector(sector) or [])})
	step = 20
	init_t = time.time()
	selection = []
	for i in range(0, len(stock_list), step):
		print(stock_list[i:i+step])
		mkdict = get_stockdata(ContextInfo, stock_code=stock_list[i:i+step], period="1d" , count=40)
		for stockcode,stockdata in mkdict.items():
			LIA0 = CompleteneLIA0(stockdata)
			if LIA0["XG"].iloc[-1] and 0.3<LIA0["PM"].iloc[-1]<0.5:
				selection.append((stockcode,LIA0["PM"].iloc[-1]))
	selection = sorted(selection, key=lambda x:x[1], reverse=True) 
	for x in selection: print(f"selection:{x} TT={time.time()-init_t:.2f}s")
	return [x[0] for x in selection][:1]

def make_30m(data:pd.DataFrame, t="30min"):
	"30min W 1D"
	data.index = pd.to_datetime(data.index, format="%Y%m%d %H:%M:%S")
	data = data.sort_index()
	resampler = data.resample(t,closed="right",label="right")
	return pd.concat(
			[resampler["high"].max().rename("high"),
			 resampler["low"].min().rename("low"),
			 resampler["close"].last().rename("close")],axis=1).dropna(subset=["close"])

def get_stock_list(sector="创业板"):
	"获取成分股列表"
	return get_stock_list_in_sector(sector)

class AcountQMT:

	def __init__(self, ContextInfo, init_money:float=100000):
		self.ContextInfo = ContextInfo
		self.ContextInfo.account_type = 'STOCK'
		self.ContextInfo.set_account(ContextInfo.accID)
		self.ContextInfo.capital=init_money
		self.ContextInfo.max_hold_money = 20000

	def buy(self, stock_code:str, money:int=10000, price:float=None):
		if money <= 0: return None
		print(f"[{stock_code}]计划买入 {money}")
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
		print(f"[{stock_code}]计划卖出{enable_count}G")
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
				"投仓资金":pos.m_nVolume*pos.m_dOpenPrice,
				"浮动资金":pos.m_nVolume*pos.m_dSettlementPrice
				}
		return holds 

def CompleteneLIA0(df: pd.DataFrame, M2=2, M5=5) -> pd.DataFrame:
	"""一次状态机"""
	if "close" in df.columns:C,H,L = df["close"],df["high"],df["low"]
	else:					   C,H,L = df["Close"],df["High"],df["Low"]
	MA2 = C.rolling(M2).mean()
	BBI = (C.rolling(1).mean() + C.rolling(3).mean() + C.rolling(6).mean() + C.rolling(12).mean()) / 4
	W1 = (2 * C + H + L) / 4
	W2 = W1.ewm(span=4, adjust=False).mean()
	W3 = W2.ewm(span=4, adjust=False).mean()
	W4 = W3.ewm(span=4, adjust=False).mean()
	S0 = W4.pct_change() * 100
	DS = S0.diff()
	B2 = (C>MA2) & (DS>0) 
	S2 = (MA2>C) | (C<=BBI)
	out = df.copy()
	out["B2"] = B2.astype(int) 
	out["S2"] = S2.astype(int)
	out["XG"] = B2 & (C>BBI)
	out["PM"] = C-MA2
	return out
