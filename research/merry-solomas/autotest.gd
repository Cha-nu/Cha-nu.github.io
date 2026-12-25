extends SceneTree
var g
var out := "user://shots/"
func shot(n):
	if DisplayServer.get_name() == "headless": return
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + n + ".png")
func wait(s): await create_timer(s, true, false, true).timeout
func key(a, down):
	var e = InputEventAction.new(); e.action = a; e.pressed = down; Input.parse_input_event(e)
func tap(a, hold := 0.05):
	key(a, true); await wait(hold); key(a, false)
func at(pos, tgt):
	g.player.global_position = pos
	var d = tgt - pos
	g.player.heading = atan2(-d.x, -d.z); g.player.cam_yaw = g.player.heading
	g.player.velocity = Vector3.ZERO
func begin(m):
	g.start(m); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	process_frame.connect(func():
		if paused and g != null: paused = false; g.hud._pause.hide(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE)
	call(OS.get_cmdline_user_args()[0])
func boot():
	var gs = load("res://scripts/game.gd")
	await wait(2.0); g = current_scene; g.save_path = "user://test_%s.cfg" % OS.get_cmdline_user_args()[0]; gs.fails = int(OS.get_environment("FAILS")); g.best = 999999999; g.best = 999999999
func motel(t):
	for x in g.city.motels: if x.title == t: return x
func santa():
	await boot(); await shot("a_menu"); begin(0); await wait(0.6)
	var c = g.couples[0]; at(c.global_position + Vector3(0, 0.1, 6), c.global_position); g.alarm = 3.0; await wait(0.5); await shot("a_panic")
	var m = motel("허니문 모텔")
	at(m.global_position + Vector3(0, 0.1, 7.0), m.global_position); await wait(0.3)
	var t = Time.get_ticks_msec()
	while not m.dead and Time.get_ticks_msec() - t < 15000: await tap("attack"); await wait(0.2)
	print("motel dead=", m.dead, " sec=", (Time.get_ticks_msec() - t) / 1000.0, " fever=", g.fever)
	await wait(0.5); await shot("a_collapse")
	var e0 = g.player.energy
	key("heavy", true); await wait(0.8); await shot("a_spin"); key("heavy", false); await wait(0.2)
	print("spin energy ", e0, " -> ", g.player.energy, " spinning=", g.player._spin)
	key("up", true); var p0 = g.player.global_position; await wait(1.0); key("up", false); print("walk dist ", p0.distance_to(g.player.global_position))
	await tap("jump"); await wait(0.25); var y = g.player.global_position.y; await tap("attack"); await wait(0.5); print("jump y ", y, " after dive ", g.player.global_position.y)
	quit()
func rudolph():
	await boot(); begin(0); await tap("char2"); await wait(0.3); print("mode(1) ", g.player.mode)
	var shots = {0: "r1", 3: "r4", 5: "k2", 6: "k3"}
	var m = motel("장미 모텔")
	at(m.global_position + Vector3(4, 0.1, 5.4), m.global_position + Vector3(4, 0, 0)); await wait(0.6)
	for i in 7:
		key("attack" if i < 4 else "heavy", true); await wait(0.03); key("attack" if i < 4 else "heavy", false)
		await wait(0.1)
		if shots.has(i): await shot("r_" + shots[i])
		var a = g.player._act; await wait(0.5 if i in [3, 5, 6] else 0.2)
		print("act ", i, " ", a)
	var c = g.couples[2]; at(c.global_position + Vector3(2.0, 0.1, 0), c.global_position); await wait(0.05); await tap("heavy", 0.03); await wait(0.25); await shot("r_couple"); print("broken ", g.broken)
	g._cupid_t = 0.0; await wait(0.2); print("cupids ", g.cupids.size())
	var h = g.player.hp; await wait(7.0); print("hp ", h, " -> ", g.player.hp)
	var cu = g.cupids[0]; at(Vector3(cu.global_position.x, 0.1, cu.global_position.z + 2.5), cu.global_position); await wait(0.1); await shot("r_cupid"); await tap("attack"); await wait(0.4); print("cupid downed ", g.downed)
	await tap("jump"); await wait(0.2); await tap("jump"); await wait(0.25); print("double jump y ", g.player.global_position.y); await tap("attack"); await wait(0.1); await shot("r_dive")
	quit()
func fever():
	await boot(); begin(1); g.fever = 100.0
	at(Vector3(18, 0.1, 74), Vector3(18, 0, -60)); await wait(0.5); await shot("f_ready"); await tap("fever"); await wait(0.3); print("mode(2) ", g.player.mode); await shot("f_start")
	key("up", true); key("run", true); await wait(1.3); await shot("f_boost"); print("speed ", g.player.speed)
	await tap("attack"); await wait(0.25); await shot("f_spin")
	var b = g.city.motels.filter(func(q): return q.boss)[0]
	var i = 0
	while not b.dead and i < 12:
		g.fever_left = 12.0
		at(b.global_position + Vector3(-6 + (i * 3) % 14, 0.1, 18), b.global_position + Vector3(-6 + (i * 3) % 14, 0, 0)); g.player.speed = 30.0
		await wait(0.55)
		if i == 1: await shot("f_ram")
		await tap("attack"); await wait(0.6); i += 1
	print("boss dead=", b.dead, " passes=", i); await wait(0.3); await shot("f_boss")
	key("up", false); key("run", false)
	print("fps ", Engine.get_frames_per_second())
	g.fever_left = 0.01; await wait(0.3); print("back to mode(1) ", g.player.mode, " fever ", g.fever)
	quit()
func flow():
	await boot()
	for k in Sfx.bank:
		var d = Sfx.bank[k].data; var pk = 0; var sum = 0.0
		for j in range(0, d.size(), 2): pk = max(pk, abs(d.decode_s16(j))); sum += pow(d.decode_s16(j) / 32768.0, 2)
		print("sfx ", k, " peak ", pk, " rms ", snapped(sqrt(sum / (d.size() / 2)), 0.01))
	begin(0); await wait(1.5); print("bgm playing ", g.sfx.bgm.playing, " len ", Sfx.music.get_length() if Sfx.music else -1)
	if Sfx.music: Sfx.music.save_to_wav(out + "bgm.wav"); Sfx.bank["scream1"].save_to_wav(out + "scream.wav")
	g.hud._toggle_pause(); print("paused ", paused)
	await wait(0.2)
	for m in g.city.motels: 
		var c = m.cells.keys(); if not m.dead: m._collapse(Vector3(1, 0, 0)); await wait(0.1)
	quiet(); await enter(); await wait(0.5); print("boss ", g.boss_id, " cut ", g.find_children("*", "Cutscene", true, false).size())
	await tap("jump"); await wait(0.3); print("skipped; cine ", g.cinematic, " cam ok ", g.player._cam.current)
	await wait(3.0); g.boss.lives = 1; g.boss.add_posture(200); at(g.boss.global_position + Vector3(0, 0.1, 4), g.boss.global_position); await wait(0.1)
	await tap("attack"); await wait(0.5); await shot("w_exec"); await wait(1.6); await shot("w_treedown"); await until(func(): return g.boss_id == "", 9.0); quiet(); await enter(); print("next boss ", g.boss_id, " tree bosses left ", g.find_children("*", "BossTree", true, false).size()); await wait(0.5); await tap("jump"); await wait(3.0)
	g.boss._groggy = 1.0; g.boss.take_hit(99999, Vector3.ZERO); await until(func(): return g.boss_id == "", 9.0); quiet(); await enter(); await wait(0.5); await tap("jump"); await wait(3.0); g.boss.lives = 1; g.boss.after_deathblow(); await wait(7.5); await shot("w_win"); print("ended ", g.ended, " score ", g.score)
	g.hud._restart(true); await wait(2.0); g = current_scene; g.best = 999999999; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; print("restart playing=", g.playing, " boss=", g.boss_mode)
	g.time_left = 0.2; await wait(2.5); await shot("w_lose"); print("time over ended=", g.ended)
	quit()
func arrow():
	await boot(); begin(0); at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); g._cupid_t = 0.0; await wait(0.2)
	g.cupids[0].global_position = Vector3(18, 2, 6)
	var t = Time.get_ticks_msec()
	while g.player.hp >= 100.0 and Time.get_ticks_msec() - t < 15000:
		await wait(0.05)
		if g.arrows.size() > 0 and not has_meta("s"): set_meta("s", 1); await wait(0.2); await shot("z_arrow")
	print("hp ", g.player.hp, " after ", (Time.get_ticks_msec() - t) / 1000.0)
	key("left", true); await wait(0.4); key("left", false)
	var cu = g.cupids[0]; at(Vector3(cu.global_position.x, 0.1, cu.global_position.z + 2.5), cu.global_position); await tap("attack"); await wait(0.3); print("downed ", g.downed)
	# 두 캐릭터의 철거 시간
	for q in [["모텔 캘리포니아", 0], ["산타몰래 모텔", 1]]:
		g.player.set_mode(q[1]); var m = motel(q[0]); var t0 = Time.get_ticks_msec(); var x = 0
		while not m.dead and Time.get_ticks_msec() - t0 < 20000:
			at(m.global_position + Vector3([-3, 0, 3][x % 3], 0.1, 5.6), m.global_position + Vector3([-3, 0, 3][x % 3], 0, 0)); x += 1
			for i in 4: await tap("attack"); await wait(0.25)
		print(q[0], " mode ", q[1], " dead=", m.dead, " sec ", (Time.get_ticks_msec() - t0) / 1000.0)
	await shot("z_end"); quit()

func move():
	await boot()
	for c in g.cars: c.queue_free()
	g.cars.clear()
	for md in 2:
		if md == 0: begin(0)
		else: g.player.set_mode(1)
		var p = g.player
		at(Vector3(18, 0.1, 70), Vector3(18, 0, 0)); await wait(0.3)
		key("up", true); await wait(0.5); var a = p.global_position; await wait(0.5); print(md, " walk m/s ", a.distance_to(p.global_position) * 2)
		key("run", true); await wait(0.5); a = p.global_position; await wait(0.5); print(md, " run m/s ", a.distance_to(p.global_position) * 2, " energy ", p.energy); await shot("v_run%d" % md); key("run", false)
		await wait(0.5); a = p.global_position; key("dash", true); await wait(0.05); key("dash", false); await wait(0.1); await shot("v_dash%d" % md); await wait(0.1); print(md, " dash dist .25s ", a.distance_to(p.global_position)); key("up", false)
		at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.4)
		var top = 0.0; await tap("jump")
		for i in 6: await wait(0.05); top = max(top, p.global_position.y)
		await tap("jump"); await wait(0.12); await shot("v_flip%d" % md)
		var top2 = 0.0
		for i in 8: await wait(0.05); top2 = max(top2, p.global_position.y)
		await tap("jump"); await wait(0.8); print(md, " jump tops ", top, " / ", top2, " landed ", p.is_on_floor(), " rot ", p._rigs[md].rotation.x)
		print(md, " state playing ", g.playing, " ended ", g.ended, " hp ", p.hp, " mode ", p.mode, " cine ", g.cinematic, " paused ", paused, " pos ", p.global_position)
		# 카메라 추적: 오른쪽으로 이동 -> 멈춤 -> 등 뒤 정렬
		at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.1)
		key("right", true); await wait(0.8); print(md, " cam lag moving right ", angle_difference(p.cam_yaw, p.heading)); key("right", false); await wait(1.5); print(md, " cam lag idle ", angle_difference(p.cam_yaw, p.heading))
		key("down", true); await wait(0.6); print(md, " cam lag back ", angle_difference(p.cam_yaw, p.heading)); key("down", false); await wait(1.6); print(md, " after stop ", angle_difference(p.cam_yaw, p.heading))
		p.look(Vector2(300, 0)); var y0 = p.cam_yaw; await wait(0.6); print(md, " manual look held ", is_equal_approx(y0, p.cam_yaw))
	quit()

func cut(id, times):
	await boot(); begin(0); g.start_boss(id, false); var t = 0.0
	for q in times: await wait(q - t); t = q; await shot("c_%s_%d" % [id, int(q * 10)])
	await wait((18.6 if id == "cake" else 12.6) - t); print("cut over cine=", g.cinematic, " vis ", g.boss.visible, " y ", g.boss.position.y, " cam ", g.player._cam.current); quit()
func cut_tree(): cut("tree", [1.5, 4.8, 6.2, 8.0, 10.5])
func cut_mall(): cut("mall", [1.5, 4.6, 6.6, 7.8, 10.6])
func skipto(id, m):
	await boot(); begin(m); g.start_boss(id, false); await wait(0.6); await tap("jump"); await wait(0.6); await shot("b_%s_intro" % id); await wait(2.6)
func tree():
	await skipto("tree", 0)
	var p = g.player; var b = g.boss; var t0 = Time.get_ticks_msec(); var shots = {}; var res = {}; var held = ""; var execs = 0
	while Time.get_ticks_msec() - t0 < 45000 and not g.ended and g.boss != null:
		await physics_frame
		if held != "": key(held, false); held = ""
		b = g.boss
		if b == null or not is_instance_valid(b): break
		if g.cinematic > 0: continue
		if b.broken:
			if not shots.has("broken"): shots.broken = 1; shot("b_broken")
			if g.can_deathblow(): held = "attack"; key(held, true); execs += 1
			else: key("up", true); await physics_frame; key("up", false); p.global_position = p.global_position.move_toward(b.global_position, 0.3)
			continue
		if b._cur.is_empty() or b._hit: continue
		var m = b.MOVES[b._cur.id]; var left = m.wind - b._t
		if m.kind == "slash" and left < 0.12 and p._parry_t > 0.25: held = "parry"
		elif m.kind == "thrust" and left < 0.16 and p._dash_age > 0.6: p.heading = atan2(-b.to_player().x * -1, -b.to_player().z * -1); held = "dash"
		elif m.kind == "sweep" and left < 0.2 and p.is_on_floor(): held = "jump"
		if held != "":
			key(held, true)
			if not shots.has(b._cur.id): shots[b._cur.id] = 1; get_tree_shot("b_" + b._cur.id)
	print("tree fight sec ", (Time.get_ticks_msec() - t0) / 1000.0, " parries ", p.parries, " mikiri ", p.mikiris, " execs ", execs, " hp ", p.hp, " boss alive ", g.boss != null, " ended ", g.ended)
	await wait(1.0); quit()
func get_tree_shot(n): await wait(0.14); await shot(n)
func treeidle():
	await skipto("tree", 1); key("parry", true); var t0 = Time.get_ticks_msec(); var mx = 0.0
	while Time.get_ticks_msec() - t0 < 9000: await physics_frame; mx = max(mx, g.player.posture)
	print("guard hold: hp ", g.player.hp, " max posture ", mx); key("parry", false); print("stun ", g.player._stun, " act ", g.player._act); g.player._stun = 0.0; g.boss._idle = 9.0; g.boss._cur = {}; g.boss._steps.clear(); await wait(0.6); await tap("drink"); await wait(1.0); print("flask ", g.player.flasks)
	g.player.hp = 1; g.player._invul = 0; g.player.receive(50, g.boss.global_position, "aoe"); await wait(1.5); await shot("b_died"); await wait(3.0); await shot("b_deadpanel")
	g.hud._restart(true); await wait(2.2); g = current_scene; g.best = 999999999; print("retry boss ", g.boss_id, " cut ", g.find_children("*", "Cutscene", true, false).size()); quit()
func mall():
	await skipto("mall", 0); var p = g.player; var b = g.boss
	b.set_physics_process(false)
	for k in ["stomp", "swing", "laser", "rain", "wave", "blackfriday", "charge", "cross", "fan", "inout"]:
		b.set_physics_process(true); b._idle = 99.0; b._busy = 0; b.enraged = k == "laser"; b.position = g.ARENA + Vector3(0, 0, -4)
		at(g.ARENA + Vector3(0, 0.1, 6 if k != "laser" else 14), b.global_position); p.hp = 100.0; p._invul = 0
		await wait(0.3); b._cast(k); await wait({"stomp": 0.9, "swing": 0.8, "laser": 0.85, "rain": 1.3, "wave": 1.5, "blackfriday": 1.6, "charge": 0.7, "cross": 0.9, "fan": 1.0, "inout": 2.0}[k]); await shot("m_" + k)
		await wait(2.4); print(k, " standing hp ", p.hp)
	# 회피: 대시 무적, 달리기 안전지대
	b.set_physics_process(false); b._steps.clear(); await wait(3.5)
	for x in g.find_children("*", "Telegraph", true, false): x.queue_free()
	b.set_physics_process(true); b.enraged = false; b._busy = 0; b._idle = 99; p.hp = 100.0; at(g.ARENA + Vector3(0, 0.1, 5), b.global_position); await wait(1.0); p.energy = 100.0
	b._cast("stomp"); await wait(1.12); await tap("dash"); await wait(0.5); print("stomp dashed hp ", p.hp)
	at(g.ARENA + Vector3(8, 0.1, 14), b.global_position); await wait(0.5); for x in g.find_children("*", "Telegraph", true, false): x.queue_free()
	await wait(0.1); b._cast("blackfriday"); await wait(0.1)
	var safe = g.find_children("*", "Telegraph", true, false).filter(func(x): return x.shape == 3)[0]; print("safe dist ", safe.global_position.distance_to(p.global_position))
	p.locked = false; key("up", true); key("run", true)
	for i in 160:
		await physics_frame
		var d = safe.global_position - p.global_position if is_instance_valid(safe) else Vector3.ZERO
		if d.length() < 1.5: break
		p.cam_yaw = atan2(-d.x, -d.z); p._look_t = 1.0
	key("up", false); key("run", false); await wait(1.5); print("ran to safe hp ", p.hp)
	b.take_hit(1300, Vector3.ZERO); print("groggy ", b._groggy); await wait(0.8); await shot("m_groggy"); quit()
func special():
	await boot(); begin(0); var m = motel("허니문 모텔"); at(m.global_position + Vector3(0, 0.1, 6.5), m.global_position); await wait(0.3)
	g.swap_gauge = 100.0; await wait(0.1); await tap("swap"); await wait(0.9); await shot("x_muda"); await wait(1.8); print("mode ", g.player.mode, " gauge ", g.swap_gauge, " motel ratio ", m.ratio(), " dead ", m.dead)
	at(Vector3(18, 0.1, -18), Vector3(18, 0, -40)); await wait(0.5); g.swap_gauge = 100.0; var b0 = g.score; await tap("swap"); await wait(1.0); await shot("x_gifts"); await wait(2.6); print("santa gifts score +", g.score - b0, " left ", g.gifts.size(), " mode ", g.player.mode)
	print("cars ", g.cars.size()); var c = g.cars[0]; at(c.global_position + c._dir.x * Vector3(9, 0, 0) + c._dir.y * Vector3(0, 0, 9) + Vector3(0, 0.1, 0), c.global_position); g.player.hp = 100.0; g.player._invul = 0; print("mode before ", g.player.mode, " fever ", g.fever_left); if g.player.mode == 2: g._fever_end()
	g.fever = 0.0; await wait(0.25); await wait(0.9); print("car ran over hp ", g.player.hp)
	c = g.cars[1]; at(c.global_position + Vector3(2.5, 0.1, 0), c.global_position); var w = g.wrecked; g.player.set_mode(0); await tap("attack"); await wait(0.35); await shot("x_wreck"); print("wrecked ", g.wrecked - w)
	quit()

func mouse(b, down):
	var e = InputEventMouseButton.new(); e.button_index = b; e.pressed = down; e.position = Vector2(640, 360); Input.parse_input_event(e)
func ctrl():
	await boot(); begin(0); var p = g.player; var acts = []
	for md in 2:
		p.set_mode(md); p.energy = 100.0; at(Vector3(18, 0.1, -40), Vector3(18, 0, -90)); await wait(0.4)
		mouse(1, true); await wait(0.08); mouse(1, false); await wait(0.1); acts = [p._act, p._spin]; await wait(0.7); print(md, " tap -> ", acts, " later spin ", p._spin, " act '", p._act, "'")
		mouse(1, true); acts = []
		for i in 90:
			await physics_frame
			var x = "spin" if p._spin else p._act
			if x != "" and (acts.is_empty() or acts[-1] != x): acts.append(x)
		if md == 1: await shot("q_hold")
		mouse(1, false); await wait(0.6); print(md, " hold -> ", acts, " after release spin ", p._spin, " act '", p._act, "'")
		p._invul = 0; p.hp = 100.0; mouse(2, true); await wait(0.1); print(md, " RMB timed: ", p.receive(18, p.global_position + p.forward() * 3, "slash")); await wait(0.5)
		print(md, " RMB held: ", p.receive(18, p.global_position + p.forward() * 3, "slash"), " hp ", p.hp); await shot("q_guard%d" % md); mouse(2, false); await wait(0.6)
		print(md, " no guard: ", p.receive(18, p.global_position + p.forward() * 3, "slash"), " hp ", p.hp); await wait(1.0)
	p.set_mode(0); p.energy = 100.0; mouse(1, true); await wait(0.6); acts = [p._spin]; mouse(2, true); await wait(0.08); print("spin ", acts, " cancelled by guard: ", not p._spin and p._guard); mouse(1, false); mouse(2, false)
	quit()

func btns(): return g.hud._menu.find_children("*", "Button", true, false)
func menu():
	await boot(); g.best = 0
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path))
	for b in btns(): print("fresh [", b.text.replace("\n", " / "), "] disabled ", b.disabled)
	await shot("n_locked")
	# solo boss kill must not unlock
	begin(0); g.start_boss("tree", false, false); await wait(2.5); g.boss_down(); await wait(0.2); print("solo kill -> ", g.cleared); await wait(5.0)
	g.hud._restart(false); await wait(1.5); g = current_scene
	begin(0); g.start_boss("tree", true, false); await wait(2.5); g.boss_down(); await wait(0.4); print("campaign tree -> ", g.cleared); await shot("n_unlock")
	g.hud._restart(false); await wait(1.5); g = current_scene; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	print("after reload cleared ", g.cleared, " best ", g.best, " in_menu ", g.in_menu)
	for b in btns(): print("then [", b.text.replace("\n", " / "), "] disabled ", b.disabled)
	await shot("n_open")
	for b in btns(): if "검성" in b.text: b.pressed.emit()
	await wait(0.5); print("button starts boss ", g.boss_id, " campaign ", g.campaign, " mode ", g.player.mode)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.save_path)); quit()

func smash():
	await boot(); begin(int(OS.get_cmdline_user_args()[1]) if OS.get_cmdline_user_args().size() > 1 else 0); var p = g.player
	print("buildings ", g.city.motels.size(), " fps start ", Engine.get_frames_per_second())
	await shot("s_start%d" % p.mode)
	var t0 = Time.get_ticks_msec(); var fevers = 0; var was = false; var worst = 999; var far = 0; var last = {}; var k = 0; var why = {}; var tp = t0
	while Time.get_ticks_msec() - t0 < 50000 and not g.boss_mode and g.playing:
		var m = null; var bd = INF
		for x in g.city.motels:
			if not x.dead and x.global_position.distance_to(p.global_position) < bd: bd = x.global_position.distance_to(p.global_position); m = x
		if m == null: break
		var now = Time.get_ticks_msec(); var tag = "sleigh" if p.mode == 2 else ("stun" if p._stun > 0 else ("travel" if bd > 14 else "near"))
		if tag == "near":
			var mg = g.magnet(p.global_position, p.forward(), 10.0)
			tag = "near:none" if mg.is_empty() else ("near:building" if g.city.motels.any(func(x): return not x.dead and x.nearest(p.global_position) == mg.pos) else "near:people")
			for ci in p.get_slide_collision_count():
				var co = p.get_slide_collision(ci).get_collider()
				if co is Prop: tag += "+prop"; break
		why[tag] = why.get(tag, 0) + (now - tp) / 1000.0; tp = now
		var q = m.nearest(p.global_position); if q == Vector3.INF: q = m.global_position
		var d = q - p.global_position; d.y = 0; p.cam_yaw = atan2(-d.x, -d.z); p._look_t = 1.0
		key("run", d.length() > 9.0); key("up", d.length() > 9.0 or p.mode == 2)
		if d.length() < 10.5 or p.mode == 2: await tap("attack")
		if d.length() > 7.0 and p._act != "" and not has_meta("pl"): set_meta("pl", 1); print("pull from ", d.length(), " pull ", p._pull); await wait(0.3); print("  now ", Vector2(q.x - p.global_position.x, q.z - p.global_position.z).length())
		if p.mode == 2 and not was: fevers += 1; await shot("s_fever")
		was = p.mode == 2
		if k % 40 == 20: worst = min(worst, Engine.get_frames_per_second())
		k += 1
		if k == 60: await shot("s_mid%d" % p.mode)
		await wait(0.06)
	var dead = 0; for x in g.city.motels: if x.dead: dead += 1
	print("sec ", (Time.get_ticks_msec() - t0) / 1000.0, " down ", dead, " fevers ", fevers, " worst fps ", worst, " time_left ", g.time_left, " hp ", p.hp, " score ", g.score)
	print("time by ", why); await shot("s_end"); quit()

func car():
	await boot(); begin(0); var p = g.player; var ok = 0
	for c in g.couples.duplicate(): c.queue_free()
	g.couples.clear()
	for i in 6:
		await wait(0.6); p.set_mode(i % 2); p.energy = 100.0; p._stun = 0.0; g.cupids.map(func(x): x.queue_free()); g.cupids.clear()
		if g.cars.is_empty(): break
		var c = g.cars[0]; var w = g.wrecked; var f = -c.global_basis.z; f.y = 0
		at(c.global_position + f.normalized() * 9.0, c.global_position); await wait(0.05)
		var mg = g.magnet(p.global_position, p.forward(), 10.0); p.cam_yaw = p.heading
		p._invul = 0.0
		print("mode ", p.mode, " mg ", mg, " car ", c.global_position, " me ", p.global_position, " fwd ", p.forward())
		key("attack", true)
		for q in 14:
			await physics_frame
			if q % 3 == 0 and is_instance_valid(c): print("   f", q, " act ", p._act, " t ", snapped(p._t, 0.01), " pull ", snapped(p._pull, 0.1), " dist ", snapped(p.global_position.distance_to(c.global_position), 0.1), " hp ", p.hp, " cine ", g.cinematic)
		key("attack", false); await wait(0.4); print("  wrecked ", g.wrecked - w)
	quit()

func over():
	await boot(); begin(0); var p = g.player
	for i in 8:
		await wait(0.5); if p.mode == 2: g._fever_end()
		g.fever = 0.0; p.hp = 100.0; p._invul = 0.0; p._stun = 0.0
		for x in g.cupids: x.queue_free()
		g.cupids.clear()
		var c = g.cars[i % g.cars.size()]; var d0 = c._dir
		at(c.global_position + Vector3(d0.x, 0, d0.y) * 9.0 + Vector3(0, 0.1, 0), c.global_position)
		var mn = 99.0; var lo = 100.0; var turned = false; var pos = p.global_position
		for q in 90:
			await physics_frame
			if not is_instance_valid(c): break
			mn = min(mn, Vector2(c.global_position.x - p.global_position.x, c.global_position.z - p.global_position.z).length()); lo = min(lo, p.hp); turned = turned or c._dir != d0
		print("hit ", lo < 100.0, " min dist ", snapped(mn, 0.1), " turned ", turned, " moved ", snapped(pos.distance_to(p.global_position), 0.1), " mode ", p.mode, " end hp ", p.hp)
	quit()

func info(t): print(t, ": boss_mode ", g.boss_mode, " id '", g.boss_id, "' broken ", g.broken, " down ", g.down_count(), " tree_down ", g.tree_down, " time ", int(g.time_left), " score ", g.score, " pos ", p3(g.player.global_position), " | ", g.hud._motels.text.replace("\n", " / "), " map ", g.hud._map.visible, " bar ", g.hud._bar.visible)
func p3(v): return v.snapped(Vector3.ONE * 0.1)
func raze_n(n): 
	for m in g.city.motels:
		if n <= 0: break
		if not m.dead: m._collapse(Vector3(1, 0, 0)); n -= 1; await wait(0.05)
func quiet(): 
	g.fever = 0.0
	if g.fever_left > 0: g._fever_end()
func until(f, t = 12.0):
	var e = Time.get_ticks_msec() + t * 1000
	while not f.call() and Time.get_ticks_msec() < e: await wait(0.1)
func stage():
	await boot(); begin(0); info("start"); await shot("g_start")
	await raze_n(14); quiet(); await wait(1.0); info("14 down"); at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.2)
	await raze_n(1); quiet(); await enter(); info("tree"); await wait(0.4); await tap("jump"); await wait(3.2)
	var ob = g.boss; g.boss_down(); ob.queue_free(); await until(func(): return g.boss_id == "", 9.0); await wait(0.4); info("back in city"); await shot("g_back")
	key("up", true); await wait(0.6); key("up", false); print("can walk ", p3(g.player.global_position), " floor ", g.player.is_on_floor(), " cam ", g.player._cam.current, " playing ", g.playing)
	info("rebuilt"); print("  whole ", g.city.motels.filter(func(m): return m.dead or m.ratio() < 1.0).size(), " couples ", g.couples.size(), " cake open ", g.city.zones.cake.open, " gear ", load("res://scripts/gear.gd").level); await raze_n(21); quiet(); await wait(1.0); info("21 down"); await raze_n(1); quiet(); await enter(); info("mall"); await wait(0.4); await tap("jump"); await wait(3.2)
	g.boss.take_hit(99999, Vector3.ZERO); await until(func(): return g.boss_id == "", 15.0); quiet(); await wait(0.6); info("back, cake locked"); print("  cake open ", g.city.zones.cake.open, " sign ", g.city.zones.cake._sign.text.replace("\n", " / ")); at(g.city.zones.cake.global_position + Vector3(0, 0.1, -12.2), Vector3.ZERO); key("up", true); await wait(1.6); key("up", false); print("  walked into locked cake: boss '", g.boss_id, "'"); await shot("g_cakelock"); await raze_n(29); quiet(); await wait(0.6); info("87 couples"); print("  cake open ", g.city.zones.cake.open); await raze_n(1); quiet(); await wait(0.4); info("90 couples"); print("  news ", g.hud._news.text); await enter(); info("cake"); await wait(0.4); await tap("jump"); await wait(3.2)
	g.boss.lives = 1; g.boss.broken = true; g.boss.after_deathblow(); await until(func(): return g.ended, 15.0); print("won ", g.ended, " cleared ", g.cleared); await wait(2.0); await shot("g_win"); quit()
func retry():
	await boot(); begin(0); at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.2)
	await raze_n(15); quiet(); await enter(); await wait(0.4); await tap("jump"); await wait(3.0); info("tree 1st")
	g.player.hp = 0.0; g.player.hurt(1.0, Vector3.ZERO); await until(func(): return g.ended); await wait(3.6)
	g.hud._restart(true); await wait(1.5); g = current_scene; g.best = 999999999; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; info("retry tree"); await wait(2.6)
	g.boss_down(); await until(func(): return g.boss_id == "", 9.0); await wait(0.4); info("back after retry"); await shot("g_retry")
	await raze_n(22); quiet(); await enter(); info("mall"); await wait(0.4); await tap("jump"); await wait(3.0)
	g.player.hp = 0.0; g.player.hurt(1.0, Vector3.ZERO); await until(func(): return g.ended); await wait(3.6)
	g.hud._restart(true); await wait(1.5); g = current_scene; g.best = 999999999; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; info("retry mall"); await wait(2.6)
	g.boss.take_hit(99999, Vector3.ZERO); await until(func(): return g.boss_id == "", 12.0); quiet(); await wait(3.5); await raze_n(30); quiet(); await enter(); info("cake"); await wait(0.4); await tap("jump"); await wait(3.0)
	g.player.hp = 0.0; g.player.hurt(1.0, Vector3.ZERO); await until(func(): return g.ended); await wait(3.6)
	g.hud._restart(true); await wait(1.5); g = current_scene; g.best = 999999999; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; info("retry cake"); await wait(2.6); g.boss.lives = 1; g.boss.after_deathblow(); await until(func(): return g.ended, 12.0); print("won ", g.ended); await wait(2.5); g.hud._restart(true); await wait(1.5); g = current_scene; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; info("new run"); quit()

func enter():
	await wait(0.4); var z = g.city.zones[g.zone_id()]; var f = z.front(); print("  zone ", z.id, " open ", z.open, " boss before entry '", g.boss_id, "' dist ", int(z.distance(g.player.global_position)))
	at(f, z.global_position); await wait(0.3); print("  at front, boss '", g.boss_id, "' dist ", snapped(z.distance(g.player.global_position), 0.1)); await shot("g_zone_" + z.id)
	g.player.cam_yaw = g.player.heading; key("up", true); await until(func(): return g.boss_id != "", 6.0); key("up", false); print("  entered -> '", g.boss_id, "'")
func zone():
	await boot(); begin(0)
	for id in ["tree", "mall"]:
		var z = g.city.zones[id]; at(z.front() + (z.front() - z.global_position).normalized() * 5.0, z.global_position); await wait(2.6); await shot("g_lock_" + id); key("up", true); await wait(2.2); key("up", false); await wait(0.2); print(id, " locked: inside ", z.inside(g.player.global_position), " boss '", g.boss_id, "' banner ", g.hud._banner.text)
	at(Vector3(18, 0.1, 30), Vector3(18, 0, 60)); await raze_n(33); await wait(0.5); await shot("g_beam"); print("all 33 down, tree open ", g.city.zones.tree.open, " mall open ", g.city.zones.mall.open)
	var z = g.city.zones.tree; g.fever = 100.0; await wait(0.3); at(z.global_position + Vector3(0, 0.1, -3), z.global_position); await wait(0.6); print("in zone during fever -> '", g.boss_id, "'"); at(z.global_position + Vector3(0, 0.1, -3), z.global_position); g.fever_left = 0.01; await wait(0.6); print("fever ended inside -> '", g.boss_id, "'"); at(z.front() + Vector3(0, 0, -4), z.global_position); await wait(0.4); g.player.cam_yaw = g.player.heading; key("up", true); await until(func(): return g.boss_id != "", 6.0); key("up", false); print("walked in -> ", g.boss_id)
	quit()

func cam_at(pos, look, fov = 50.0):
	var c = get_meta("pc") if has_meta("pc") else null
	if c == null or not is_instance_valid(c): c = Camera3D.new(); g.add_child(c); set_meta("pc", c); c.far = 420.0
	c.fov = fov; c.global_position = pos; c.look_at(look); c.make_current()
func nolabels():
	for l in g.fx.find_children("*", "Label3D", true, false) + g.player.find_children("*", "Label3D", true, false): l.visible = false
func promo():
	await boot(); g.hud._menu.hide(); begin(0); g.hud._play.hide(); var p = g.player
	var m = motel("허니문 모텔"); var c = m.global_position; at(c + Vector3(0.5, 0.05, 9.5), c + Vector3(0.5, 0, 20)); g.fever = 0.0
	for x in g.city.find_children("*", "", true, false):
		if x is Prop and x.global_position.distance_to(c) < 24.0: x.queue_free()
	for x in g.cars: x.global_position.y = -50.0
	cam_at(c + Vector3(-1.2, 1.1, 14.6), c + Vector3(0.6, 3.6, 0), 60.0); await wait(0.4)
	p.heading = PI; p.cam_yaw = PI; await wait(0.3); m._collapse(Vector3(0, 0, 3)); await wait(0.42); nolabels(); await shot("P_hero")
	for x in g.find_children("*", "Label3D", true, false): if x.text == "": x.queue_free()
	await wait(3.0); g.fever = 0.0
	var m2 = motel("장미 모텔"); at(m2.global_position + Vector3(0, 0.1, 12), m2.global_position); await wait(0.2); g._fever_start(); m2._collapse(Vector3(0, 0, 2)); var c2 = p.global_position; cam_at(c2 + Vector3(6.5, 2.2, 7.0), c2 + Vector3(0, 1.8, -3), 55.0); await wait(0.35); nolabels(); await shot("P_sleigh"); g._fever_end()
	quit()
func promob():
	await boot(); begin(0); g.hud._play.hide()
	g.start_boss("tree", false, false); await wait(3.0); g.hud._play.hide(); var a = g.ARENA; g.player.global_position = a + Vector3(0, 0.1, 0); g.boss.position = a + Vector3(0, 0, -5); await wait(0.1); cam_at(a + Vector3(4.2, 1.4, 6.0), a + Vector3(-0.3, 2.6, -3), 55.0); await wait(0.5); nolabels(); await shot("P_tree")
	g.boss.queue_free(); remove_meta("pc"); g.start_boss("mall", false, false); await wait(3.0); g.hud._play.hide(); g.player.global_position = a + Vector3(0, 0.1, 4); cam_at(a + Vector3(3.0, 1.2, 11.0), a + Vector3(0, 6.2, -6), 62.0); await wait(0.4); nolabels(); await shot("P_mall"); quit()

func err(): # 몸/카메라가 보스 방향에서 벗어난 각도(도)
	var b = g.boss.global_position - g.player.global_position; var y = atan2(-b.x, -b.z)
	return "body %d cam %d dist %.1f" % [int(abs(rad_to_deg(angle_difference(g.player.heading, y)))), int(abs(rad_to_deg(angle_difference(g.player.cam_yaw, y)))), Vector2(b.x, b.z).length()]
func nudge(): 
	for i in 10:
		var e = InputEventMouseMotion.new(); e.relative = Vector2(60, 0); g.player.look(e.relative); await physics_frame
func focus():
	await boot(); begin(0); var p = g.player
	for id in ["tree", "mall"]:
		g.start_boss(id, false, false); await wait(3.2); p.locked = true; g.boss.set_physics_process(false); g.boss.set_process(false); p._invul = 99.0
		await wait(0.5); print(id, " idle ", err())
		key("left", true); await wait(1.5); print(" strafe left ", err()); await shot("l_strafe_" + id); key("left", false)
		key("down", true); await wait(0.8); print(" back ", err()); key("down", false)
		await nudge(); print(" mouse moved ", err())
		key("run", true); key("right", true); await wait(0.8); print(" run right ", err(), " running ", p._running); key("run", false); key("right", false); await wait(0.5)
		mouse(3, true); await wait(0.1); mouse(3, false); await wait(0.1); print(" wheel click -> locked ", p.locked); await nudge(); await wait(0.1); print(" free look ", err()); await shot("l_free_" + id)
		mouse(3, true); await wait(0.1); mouse(3, false); await wait(0.6); print(" again -> locked ", p.locked, " ", err())
		g.boss.queue_free(); g.boss = null; await wait(0.2)
	print("no boss: focusing ", p.focusing()); quit()

func treehit():
	await skipto("tree", 0)
	var p = g.player; var b = g.boss; var t0 = Time.get_ticks_msec(); var shots = {}; var res = {}; var held = ""; var execs = 0
	while Time.get_ticks_msec() - t0 < 45000 and not g.ended and g.boss != null:
		await physics_frame
		if held != "": key(held, false); held = ""
		b = g.boss
		if b == null or not is_instance_valid(b): break
		if g.cinematic > 0: continue
		if b.broken:
			if not shots.has("broken"): shots.broken = 1; shot("b_broken")
			if g.can_deathblow(): held = "attack"; key(held, true); execs += 1
			else: key("up", true); await physics_frame; key("up", false); p.global_position = p.global_position.move_toward(b.global_position, 0.3)
			continue
		if b._cur.is_empty() or b._hit:
			if b.dist() < 5.0 and p._act == "" and p._parry_t > 0.3: held = "attack"; key(held, true)
			continue
		var m = b.MOVES[b._cur.id]; var left = m.wind - b._t
		if m.kind == "slash" and left < 0.12 and p._parry_t > 0.25: held = "parry"
		elif m.kind == "thrust" and left < 0.16 and p._dash_age > 0.6: p.heading = atan2(-b.to_player().x * -1, -b.to_player().z * -1); held = "dash"
		elif m.kind == "sweep" and left < 0.2 and p.is_on_floor(): held = "jump"
		if held != "":
			key(held, true)
			if not shots.has(b._cur.id): shots[b._cur.id] = 1; get_tree_shot("b_" + b._cur.id)
	print("(attacking) tree fight sec ", (Time.get_ticks_msec() - t0) / 1000.0, " parries ", p.parries, " mikiri ", p.mikiris, " execs ", execs, " hp ", p.hp, " boss alive ", g.boss != null, " ended ", g.ended)
	await wait(1.0); quit()

func rate():
	await skipto("tree", 0); var b = g.boss; b.set_physics_process(false)
	for f in [1.0, 0.9, 0.8, 0.5, 0.3, 0.1]:
		b.hp = b.max_hp * f; var n = 0; b.posture = 0.0; b.broken = false
		while not b.broken and n < 50: b.add_posture(11.0); n += 1
		print("hp ", f, " rate ", snapped(b.posture_rate(), 0.01), " parries to break ", n)
	quit()

func phase2():
	await skipto("tree", 0); var p = g.player; var b = g.boss; print("before: enraged ", b.enraged, " lives ", b.lives)
	b.hp = b.max_hp * 0.3; b.add_posture(60.0); at(b.global_position + Vector3(0, 0.1, 4), b.global_position); await wait(0.2); print("broken ", b.broken); await tap("attack"); await wait(2.4); await tap("jump"); await wait(0.6); await shot("2_intro"); print("phase2: enraged ", b.enraged, " lives ", b.lives, " title ", b.title, " cine ", snapped(g.cinematic, 0.1), " hp ", b.hp); await wait(1.6); await shot("2_hint")
	var feints = 0; var holds = 0; var quicks = 0; var hits = 0; var lead = []; var t = 0.0; var tt = -1.0; var last = {}; var was_hit = false; var fake_ting = 0; var shot1 = false
	var t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 38000:
		await physics_frame; t += 1.0 / 60.0; p.hp = 100.0; p._invul = 1.0; b.posture = 0.0; b.hp = b.max_hp; p.global_position = p.global_position.lerp(b.global_position + (p.global_position - b.global_position).normalized() * 4.0, 0.05)
		if not is_same(b._cur, last):
			if not last.is_empty() and last.get("feint", false):
				feints += 1
				if tt > 0: fake_ting += 1
			last = b._cur; tt = -1.0; was_hit = false
			if not b._cur.is_empty():
				pass
				pass
		if b._cur.is_empty(): continue
		if b._ting and tt < 0: tt = t
		if b._hit and not was_hit: was_hit = true; hits += 1; if tt > 0: lead.append(snapped(t - tt, 0.01))
	print("38s: attacks ", hits, " feints ", feints, " holds ", holds, " quicks ", quicks, " feints that flashed ", fake_ting, " | flash->hit sec min ", lead.min(), " max ", lead.max()); quit()

## 장판을 보고 피하는 봇. react = 터지기 몇 초 전에 대시하나
func dodge():
	await skipto("mall", 0); var p = g.player; var b = g.boss; var ph = int(OS.get_cmdline_user_args()[1]); var react = 0.14
	if ph > 0: b._marks = [0.33] if ph == 1 else []; b.hp = b.max_hp * [1.0, 0.6, 0.3][ph]; b.enraged = true
	var hits = 0; var lost = 0.0; var hp0 = p.hp; var t0 = Time.get_ticks_msec(); var bh = b.hp; var held = ""; var casts = {}; var lastc = ""; var by = {}
	while Time.get_ticks_msec() - t0 < 40000 and is_instance_valid(b) and not b.dead:
		await physics_frame
		if held != "": key(held, false); held = ""
		if b._last != lastc or b._anim_t < 0.02: lastc = b._last; if b._anim_t < 0.02: casts[b._last] = casts.get(b._last, 0) + 1
		if p.hp < hp0 - 0.5: hits += 1; lost += hp0 - p.hp; by[b._last] = by.get(b._last, 0) + 1
		p.hp = 100.0; hp0 = 100.0
		if b.hp < b.max_hp * [0.67, 0.35, 0.05][ph] : bh += b.max_hp * 0.1; b.hp += b.max_hp * 0.1
		var safe = null; var danger = false; var leave = Vector3.ZERO
		for x in g.find_children("*", "Telegraph", true, false):
			if x.shape == 3: safe = x
			elif x.shape == 4:
				var r = Vector2(p.global_position.x - x.global_position.x, p.global_position.z - x.global_position.z).length() - x.size.x
				if r > 0 and r < 2.6 and p.is_on_floor(): held = "jump"
			elif x.contains(p.global_position):
				var left = x.wind - x._t
				if left < react and p._dash <= 0: danger = true
				var o = p.global_position - x.global_position; o.y = 0; leave = o.normalized() if x.shape != 1 else x.global_basis.x * (1.0 if x.to_local(p.global_position).x > 0 else -1.0)
		var go = Vector3.ZERO
		if safe != null and safe.contains(p.global_position): go = safe.global_position - p.global_position; go.y = 0; go = go.normalized()
		elif leave != Vector3.ZERO: go = leave
		elif b.dist() > 6.5: go = b.global_position - p.global_position; go.y = 0; go = go.normalized()
		var l = go.rotated(Vector3.UP, -p.cam_yaw)
		key("right", l.x > 0.38); key("left", l.x < -0.38); key("down", l.z > 0.38); key("up", l.z < -0.38); key("run", go != Vector3.ZERO and (safe != null or leave != Vector3.ZERO or b.dist() > 10))
		if danger: held = "dash"
		elif held == "" and go == Vector3.ZERO and p._act == "": held = "attack"
		if held != "": key(held, true)
	print("phase ", ph, ": 40s hits ", hits, " dmg ", int(lost), " dealt ", int(bh - b.hp) if is_instance_valid(b) else "dead", " casts ", casts, " hit by ", by); quit()

func ending(win, times):
	await boot(); begin(0); g.campaign = win; g.finish(win, "솔로 천국 완성" if win else "크리스마스가 끝났다"); await wait(1.3); var t = 0.0; var n = "w" if win else "l"
	for q in times: await wait(q - t); t = q; await shot("e_%s_%d" % [n, int(q * 10)])
	await wait((19.6 if win else 16.4) - t); print("panel ", g.hud._over.visible, " cam ", g._ending._cam.current, " mouse ", Input.mouse_mode, " cut hidden ", not g.hud._cut.visible); await shot("e_%s_end" % n); quit()
func end_win(): ending(true, [2.0, 5.0, 7.4, 9.8, 12.3, 13.6, 14.5, 17.6])
func end_lose(): ending(false, [1.0, 2.5, 3.2, 6.0, 9.6, 14.0])
func end_skip(): # 도중에 건너뛰기 + 두 번째는 마지막 장면만
	for win in [false, true]:
		await boot() if g == null else true
		for at_ in [0.6, 2.4, 9.0]:
			Ending_seen().clear(); begin(0); g.campaign = win; g.finish(win, "x"); await wait(1.3 + at_); await tap("jump"); await wait(0.3)
			print(win, " skip at ", at_, " panel ", g.hud._over.visible, " deer ", g._ending._deer.visible, " santa ", g._ending._santa.position); g.hud._restart(false); await wait(1.0); g = current_scene
		begin(0); g.campaign = win; g.finish(win, "x"); await wait(1.5); print(win, " second time panel ", g.hud._over.visible); g.hud._restart(false); await wait(1.0); g = current_scene
	quit()
func Ending_seen(): return load("res://scripts/ending.gd").seen

func cut_cake(): cut("cake", [2.0, 5.4, 8.6, 11.0, 13.0, 16.5])
func cut_mall2(): cut("mall", [8.0, 10.8])
## 케이크 커플: 섬광이면 패링, 장판이면 대시하는 봇. 0/1 = 페이즈
func cake():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.2); var p = g.player; var b = g.boss; var ph = int(OS.get_cmdline_user_args()[1]); var shots = OS.get_cmdline_user_args().size() > 2
	if ph == 1: b.enraged = true; b._reveal()
	var ld = ""; var dn = {}; var hb = {}; var fd = 0.0; var fc = 0; var hits = 0; var by = {}; var acts = {}; var last = ""; var last_who = -1; var held = ""; var fakes = 0; var lc = {}; var flash = {}; var tt = 0.0; var t = 0.0; var lead = []; var execs = 0; var parr0 = 0; var figs = {}; var bh = 0.0; var hp1 = b.hp; var dealt = 0.0; var t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 45000 and is_instance_valid(b) and not b.dead:
		await physics_frame; t += 1.0 / 60.0
		if held != "": key(held, false); held = ""
		if b.state == "dance": fd += b.dist(); fc += 1
		if b.last_dance != ld: ld = b.last_dance; dn[ld] = dn.get(ld, 0) + 1
		if p.hp < 99.5: hb[ld] = hb.get(ld, 0) + 1
		if p.hp < 99.5: hits += 1; by[last] = by.get(last, 0) + 1
		p.hp = 100.0; dealt += max(0.0, hp1 - b.hp); hp1 = b.hp
		if g.cinematic > 0: continue
		if b.broken:
			if g.can_deathblow(): held = "attack"; key(held, true); execs += 1
			continue
		var nm = b.state + ("" if b.state in ["dance"] else "2" if b.duet else ("B" if b.who == 1 else "G"))
		if nm != last: last = nm; acts[nm] = acts.get(nm, 0) + 1
		if shots and b.state == "dance" and not figs.has(b.figure()) and fmod(b._bar, 2.0) > 0.9: figs[b.figure()] = 1; await shot("k_fig%d" % b.figure())
		if shots and not figs.has(nm) and b._st > 0.45: figs[nm] = 1; await shot("k_" + nm)
		if not is_same(b._cut, lc):
			if lc.get("fake", false): fakes += 1
			lc = b._cut; tt = -1.0
		if b._ting and tt < 0 and not b._cut.is_empty(): tt = t
		if b._hit and tt > 0: lead.append(snapped(t - tt, 0.01)); tt = 0.0
		var go = Vector3.ZERO; var danger = false
		for x in g.find_children("*", "Telegraph", true, false):
			if x.shape == 4:
				var r = Vector2(p.global_position.x - x.global_position.x, p.global_position.z - x.global_position.z).length() - x.size.x
				if r > 0 and r < 2.6 and p.is_on_floor(): held = "jump"
			elif x.contains(p.global_position):
				if x.wind - x._t < 0.14 and p._dash <= 0: danger = true
				var o = p.global_position - x.global_position; o.y = 0; go = o.normalized() if x.shape != 1 else x.global_basis.x * (1.0 if x.to_local(p.global_position).x > 0 else -1.0)
		if go == Vector3.ZERO and b.state == "rest" and b.dist() > 2.5: go = (b.global_position - p.global_position) * Vector3(1, 0, 1); go = go.normalized()
		var l = go.rotated(Vector3.UP, -p.cam_yaw)
		key("right", l.x > 0.38); key("left", l.x < -0.38); key("down", l.z > 0.38); key("up", l.z < -0.38); key("run", go != Vector3.ZERO)
		if danger: held = "dash"
		elif b.state == "act" and not b._cut.is_empty() and b._ting and not b._hit and b.CUTS[b._cut.id].wind - b._cut.t < 0.12 and p._parry_t > 0.25 and b._cut.id != "lunge": held = "parry"
		elif not b._cut.is_empty() and b._cut.id == "lunge" and not b._hit and b.CUTS.lunge.wind - b._cut.t < 0.16 and p._dash_age > 0.5:
			var ld2 = b.pos[1] - p.global_position; p.heading = atan2(-ld2.x, -ld2.z); held = "dash"
		elif b.sweep_in > 0.0 and b.sweep_in < 0.2 and p.is_on_floor(): held = "jump"
		elif held == "" and b.state == "rest" and b.dist() < 4.5 and p._act == "": held = "attack"
		if held != "": key(held, true)
	print("phase ", ph, " sec ", (Time.get_ticks_msec() - t0) / 1000.0, " hits ", hits, " by ", by, " parries ", p.parries, " mikiri ", p.mikiris, " fakes ", fakes, " execs ", execs, " dealt ", int(dealt), " flash->hit ", lead.min() if lead else 0, "~", lead.max() if lead else 0, " states ", acts, " dances ", dn, " hit by ", hb, " far ", snapped(fd / max(fc, 1), 0.1), " dead ", not is_instance_valid(b) or b.dead); quit()
func mall2(): # 앉은 1페이즈와 일어서기
	await skipto("mall", 0); var p = g.player; var b = g.boss; p._invul = 999.0; b._idle = 99.0; await shot("m2_sit"); var q0 = b.position
	b._idle = 0.0; await wait(5.0); print("seated moved ", snapped(b.position.distance_to(q0), 0.01), " legs ", b.rig.leg_l.visible, " y ", snapped(b.rig.position.y, 0.1)); b._busy = 0.0; b._idle = 99; b._steps.clear(); b._cast("swing"); await wait(0.9); await shot("m2_swing")
	b.take_hit(1000, Vector3.ZERO); print("groggy ", b._groggy, " seated ", b.seated); await wait(1.0); await shot("m2_grog"); await wait(3.8); await shot("m2_rise"); await wait(1.4); print("seated ", b.seated, " legs ", b.rig.leg_l.visible, " y ", snapped(b.rig.position.y, 0.1), " cine ", snapped(g.cinematic, 0.1)); await shot("m2_stand"); await wait(2.0); b._idle = 0.0; await wait(4.0); print("moved ", snapped(b.position.distance_to(q0), 0.1)); quit()

func dancing():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.0); var b = g.boss; g.player._invul = 999.0; g.hud._banner.hide(); var n = 0; var last = -9; 
	while n < 4:
		await physics_frame; b._st = 0.0
		if fmod(b._bar, 2.0) > 0.9 and b.figure() != last: last = b.figure(); await shot("d_%d" % last); n += 1
	b.state = "dance"; b._st = 9.0; await wait(0.9); await shot("d_go"); print("fps ", Engine.get_frames_per_second(), " waltz ", Sfx.waltz != null and g.sfx.bgm.stream == Sfx.waltz)
	b.broken = false; b._break(); await wait(0.5); await shot("d_broken"); b.broken = false; b.after_deathblow(); await wait(1.2); await shot("d_act2"); await wait(3.4); await shot("d_p2a"); await wait(1.6); await shot("d_p2b"); quit()
func cakezone():
	await boot(); begin(0); g.boss_id = "mall"; g.tree_down = true; g._home = Vector3(0, 0.1, -59.6); g._to_city(); quiet(); await wait(1.2); await shot("g_cake"); at(Vector3(0, 0.1, -17), Vector3.ZERO); await wait(0.8); await shot("g_zone_cake"); quit()

## 춤 하나씩 지정해서 화면과 판정 확인
func dances():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.2); var b = g.boss; var p = g.player; g.hud._banner.hide(); p._invul = 999.0
	for q in [[1, "지그", 1.3], [1, "사라반드", 1.5], [0, "갈리아르드", 0.4], [0, "쿠랑트", 0.6], [0, "모리스 댄스", 1.1], [0, "볼타", 0.6]]:
		b._reset(); b.who = q[0]; b.pos[q[0]] = p.global_position + Vector3(0, 0, -5); b._go("act"); b.last_dance = q[1]
		if q[0] == 1:
			for d in b.LADY_DANCES[0]: if d[0] == q[1]: b._cuts = d[1].duplicate()
			b._next_cut()
		else:
			for d in b.GENT_DANCES: if d[0] == q[1]: b._gent(d[1])
		await wait(q[2]); await shot("n_" + str(q[2]) + ("L" if q[0] else "G")); await wait(0.5)
	b.enraged = true; b._reveal()
	b._reset(); b.duet = true; b.pos[0] = p.global_position + Vector3(4, 0, -4); b.pos[1] = p.global_position + Vector3(-3, 0, -3); b._go("act"); b._duet("PDPD"); await wait(1.2); await shot("n_duet1"); await wait(0.45); await shot("n_duet2"); quit()

## 모든 듀엣을 순서대로 봇이 받아낸다
func duets():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.2); var b = g.boss; var p = g.player; b.enraged = true; b._reveal(); var a = int(OS.get_cmdline_user_args()[1]); var idx = 0
	for q in b.DUETS:
		idx += 1
		if idx % 2 != a: continue
		b._reset(); b.duet = true; b.pos[0] = p.global_position + Vector3(4, 0, -4); b.pos[1] = p.global_position + Vector3(-3, 0, -3); b._go("act"); b.last_dance = q[0]; b._duet(q[1]); b.posture = 0.0; b.hp = b.max_hp; p.hp = 100.0; p.energy = 100.0; p._invul = 0.0
		var pr = p.parries; var mk = p.mikiris; var held = ""; var jumps = 0; var dodges = 0; var log_ = ""
		while b.state == "act":
			await physics_frame
			if held != "": key(held, false); held = ""
			b.posture = 0.0; p.energy = 100.0
			for x in g.find_children("*", "Telegraph", true, false):
				if x.contains(p.global_position) and x.wind - x._t < 0.14 and p._dash <= 0 and p._dash_age > 0.3: held = "dash"; dodges += 1
			var c = b._cut
			if held == "" and not c.is_empty() and not b._hit:
				var left = b.CUTS[c.id].wind - c.t
				if c.id == "lunge" and left < 0.16 and p._dash_age > 0.4:
					var d = b.pos[1] - p.global_position; p.heading = atan2(-d.x, -d.z); held = "dash"
				elif c.id != "lunge" and left < 0.12 and p._parry_t > 0.25: held = "parry"
			if held == "" and b.sweep_in > 0.0 and b.sweep_in < 0.2 and p.is_on_floor(): held = "jump"; jumps += 1
			if held != "": key(held, true); await physics_frame
		if held != "": key(held, false)
		print(q[0], " ", q[1], " -> parry ", p.parries - pr, " mikiri ", p.mikiris - mk, " jump ", jumps, " dodge ", dodges, " hp ", p.hp); await wait(0.6)
	quit()
func treechain(): # 트리 2페이즈: 간파/하단 연계
	await skipto("tree", 0); var b = g.boss; var p = g.player; b.enraged = true
	for q in [["thrust", "sweep"], ["sweep", "thrust"], ["thrust", "thrust"], ["sweep", "thrust", "sweep"]]:
		at(b.global_position + Vector3(0, 0.1, 5), b.global_position); b._cur = {}; b._steps = q.duplicate(); b._idle = 0.0; p.hp = 100.0; p._invul = 0.0; b.hp = b.max_hp; var mk = p.mikiris; var jumps = 0; var held = ""; var n = 0
		while n < 420:
			n += 1; await physics_frame
			if held != "": key(held, false); held = ""
			b.posture = 0.0; p.energy = 100.0
			if b._cur.is_empty():
				b._idle = max(b._idle, 0.5) if b._steps.is_empty() else b._idle
				if b._steps.is_empty() and n > 60: break
				continue
			if b._hit: continue
			var left = b.MOVES[b._cur.id].wind - b._t
			if b._cur.id == "thrust" and left < 0.16 and p._dash_age > 0.4: var d = b.to_player(); p.heading = atan2(d.x, d.z); held = "dash"
			elif b._cur.id == "sweep" and left < 0.2 and p.is_on_floor(): held = "jump"; jumps += 1
			if held != "": key(held, true)
		print(q, " mikiri ", p.mikiris - mk, " jump ", jumps, " hp ", p.hp)
	quit()

## 3페이즈 전환 컷신과 마무리 컷신. 인자 = 쓰러지는 쪽
func fallcut():
	await boot(); InputMap.action_erase_events("jump"); InputMap.action_erase_events("attack"); begin(0); g.start_boss("cake", false, false); await wait(3.2); var b = g.boss; var f = int(OS.get_cmdline_user_args()[1]); b.enraged = true; b._reveal(); b.lives = 2; b._break(); await wait(0.3)
	var p = g.player; p.global_position = b.pos[f] + Vector3(-1.0 if f == 0 else 1.0, 0.1, 1.5); await physics_frame; g.deathblow(); await wait(1.6); var t = 0.0
	for q in [2.9, 6.0, 8.5, 13.0, 16.0]: await wait(q - t); t = q; await shot("f%d_%d" % [f, int(q * 10)])
	print("fallen ", b.fallen, " want ", f, " lives ", b.lives, " cine ", snapped(g.cinematic, 0.1), " cam ", p._cam.current, " vis ", p.visible, " title ", b.title, " waltz ", g.sfx.bgm.stream == Sfx.waltz and g.sfx.bgm.playing)
	p._invul = 999.0; await wait(3.4); await shot("f%d_raise" % f); await wait(2.6); await shot("f%d_duet" % f)
	b._break(); await wait(0.3); p.global_position = b.global_position + Vector3(0, 0.1, 2.5); await physics_frame; g.deathblow(); await wait(1.6); t = 0.0
	for q in [2.0, 5.3, 10.9, 12.4, 13.7, 15.2, 18.0, 24.2, 25.1]: await wait(q - t); t = q; await shot("e%d_%d" % [f, int(q * 10)])
	await wait(3.0); print("after: boss ", g.boss, " cam ", p._cam.current, " ended ", g.ended); await wait(6.5); print("ended ", g.ended); quit()
## 3페이즈 봇: 45초
func act3():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.2); var b = g.boss; var p = g.player; var f = int(OS.get_cmdline_user_args()[1]); b.enraged = true; b._reveal(); b.lives = 2; b.struck = f; b.after_deathblow(); await wait(1.0); await tap("jump"); await wait(2.6)
	var t0 = Time.get_ticks_msec(); var held = ""; var acts = {}; var last = ""; var by = {}; var hits = 0; var hurt = 0; var passive = OS.get_cmdline_user_args().size() > 2; var pr = p.parries; var mk = p.mikiris; var hp0 = b.hp; var dealt = 0.0; var maxoff = 0.0; var died = -1.0
	while Time.get_ticks_msec() - t0 < 45000 and is_instance_valid(b) and not b.dead and b.lives > 0:
		await physics_frame
		if held != "": key(held, false); held = ""
		if p.hp < 99.5: hits += 1; by[last] = by.get(last, 0) + 1
		p.hp = 100.0; p.energy = 100.0; dealt += max(0.0, hp0 - b.hp); hp0 = b.hp; maxoff = max(maxoff, b.pos[f].y)
		if g.cinematic > 0: continue
		if b.broken:
			if died < 0: died = (Time.get_ticks_msec() - t0) / 1000.0
			b._broken_t = 0.0; continue
		var nm = b.state + ("2" if b.duet else "")
		if nm != last: last = nm; acts[nm] = acts.get(nm, 0) + 1
		var c = b._cut
		for x in g.find_children("*", "Telegraph", true, false):
			if x.contains(p.global_position) and x.wind - x._t < 0.14 and p._dash <= 0 and p._dash_age > 0.3 and x.shape != 4: held = "dash"
			elif x.shape == 4 and absf(Vector2(x.global_position.x - p.global_position.x, x.global_position.z - p.global_position.z).length() - x.size.x) < 2.4 and p.is_on_floor(): held = "jump"
		if held == "" and not c.is_empty() and not b._hit:
			var left = b.CUTS[c.id].wind - c.t
			if c.id == "lunge" and left < 0.16 and p._dash_age > 0.4: var d = b.pos[1] - p.global_position; p.heading = atan2(-d.x, -d.z); held = "dash"
			elif c.id != "lunge" and left < 0.12 and p._parry_t > 0.25: held = "parry"
		if held == "" and b.sweep_in > 0.0 and b.sweep_in < 0.2 and p.is_on_floor(): held = "jump"
		if held == "" and not passive and b.state in ["rest", "raise"]:
			if b.dist() > 2.6: p.global_position = p.global_position.move_toward(b.global_position, 0.12); at(p.global_position, b.global_position)
			elif Engine.get_physics_frames() % 12 == 0: held = "attack"
		if held != "": key(held, true)
	print("p3 fallen ", f, " hits ", hits, " by ", by, " parry ", p.parries - pr, " mikiri ", p.mikiris - mk, " dealt ", int(dealt), " first break ", died, " states ", acts, " tries ", b._tries); quit()

## 공격 동작을 가까이에서 연속으로 찍는다 (다리가 붙어 있는지)
func limbs():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.0); var b = g.boss; var p = g.player; g.hud._banner.hide(); p._invul = 999.0; g.hud._play.hide()
	var cam = Camera3D.new(); g.add_child(cam); cam.fov = 40.0; cam.make_current(); var n = 0
	for q in [["turn", 0.45], ["turn", 0.62], ["whip", 0.45], ["arab", 0.7], ["arab", 1.05], ["lunge", 0.95]]:
		b._reset(); b.who = 1; b.pos[1] = p.global_position + Vector3(0, 0, -3); b._go("act"); b._cuts = []; b._cut_start(q[0], 1.0)
		while b._cut.get("t", 9.0) < q[1]: await physics_frame
		cam.global_position = b.pos[1] + Vector3(6.5, 2.6, 1.5); cam.look_at(b.pos[1] + Vector3(0, 1.9, 0)); await shot("l_%d" % n); n += 1
	for q in [["jete", 0.45], ["cossack", 0.5], ["chasse", 0.8]]:
		b._reset(); b.who = 0; b.pos[0] = p.global_position + Vector3(0, 0, -5); b._go("act"); b._gent(q[0]); await wait(q[1])
		cam.global_position = b.pos[0] + Vector3(7.5, 2.6, 1.5); cam.look_at(b.pos[0] + Vector3(0, 1.9, 0)); await shot("l_%d" % n); n += 1
	p.visible = true; b._reset(); b.state = "dance"
	for q in ["s1", "s3"]:
		await wait(0.6); cam.global_position = p.global_position + Vector3(4.6, 1.8, 0.5); cam.look_at(p.global_position + Vector3(0, 1.1, 0)); key("attack", true); await wait(0.05); key("attack", false); await wait(0.12); await shot("l_%d" % n); n += 1
	await tap("dash", 0.03); await wait(0.05); cam.global_position = p.global_position + Vector3(4.6, 1.8, 0.5); cam.look_at(p.global_position + Vector3(0, 1.1, 0)); await shot("l_11"); quit()

func deaf(): for a in ["jump", "attack", "heavy", "parry"]: InputMap.action_erase_events(a)
func opening():
	await boot(); deaf(); g.begin_story(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; var t = 0.0
	for q in [1.5, 5.6, 8.6, 13.8, 16.0, 18.3, 21.6]: await wait(q - t); t = q; await shot("o_%d" % int(q * 10))
	await wait(2.0); print("opening over: playing ", g.playing, " vis ", g.player.visible, " cam ", g.player._cam.current, " seen ", Opening.seen); await shot("o_play"); quit()
func shed():
	await skipto("tree", 0); deaf(); var b = g.boss; b.lives = 2; b.broken = false; b.after_deathblow(); var t = 0.0
	for q in [1.5, 4.2, 6.2, 7.6, 9.6]: await wait(q - t); t = q; await shot("s_%d" % int(q * 10))
	await wait(4.5); print("shed over cine ", g.cinematic, " vis ", g.player.visible, " enraged ", b.enraged, " acting '", b.acting, "'"); await shot("s_fight"); quit()
func stomp(): # 간파 → 밟기 → 반격
	await skipto("tree", 0); deaf(); var b = g.boss; var p = g.player
	for md in [0, 1]:
		p.set_mode(md, true); b.posture = 0.0; b.hp = b.max_hp; b._cur = {}; b._steps = ["thrust"]; b._idle = 0.0; at(b.global_position + Vector3(0, 0.1, 5), b.global_position); p._invul = 0.0; var n = 0; var hp0 = b.hp
		while n < 300 and not p.stomping():
			n += 1; await physics_frame
			if not b._cur.is_empty() and b._cur.id == "thrust" and b.MOVES.thrust.wind - b._t < 0.14 and p._dash_age > 0.4: var d = b.to_player(); p.heading = atan2(d.x, d.z); key("dash", true); await physics_frame; key("dash", false)
		var cam = Camera3D.new(); g.add_child(cam); cam.fov = 50; cam.make_current(); var side = p.forward().cross(Vector3.UP); g.hud._play.hide(); cam.global_position = p.global_position - side * 8 + Vector3(0, 2.4, 0) + p.forward() * 1.5; cam.look_at(p.global_position + p.forward() * 1.5 + Vector3(0, 1.6, 0))
		for q in 3:
			while p.stomping() and 1.0 - p._stomp / p.STOMP < [0.16, 0.5, 0.74][q]: await physics_frame
			await shot("t_%d_%d" % [md, q])
		await wait(0.7); print("mode ", md, " mikiri ", p.mikiris, " hp -", hp0 - b.hp, " posture ", snapped(b.posture, 0.1), " player y ", snapped(p.global_position.y, 0.01), " hp ", p.hp); await wait(0.5)
	quit()

## 새 의상 앞뒤 모습
func looks():
	await boot(); begin(0); g.start_boss("cake", false, false); await wait(3.0); var b = g.boss; g.hud._play.hide(); g.player.visible = false; g.cinematic = 999.0; b.scripted = true; b.acting = ["hold", "stand"]
	var c = b.position; b.pos[0] = c + Vector3(-1.1, 0, 0); b.pos[1] = c + Vector3(1.1, 0, 0); var cam = Camera3D.new(); g.add_child(cam); cam.fov = 42; cam.make_current()
	for q in [[PI, 0.0, "front"], [0.0, 0.0, "back"], [PI, 1.0, "face"]]:
		b.yaw[0] = q[0]; b.yaw[1] = q[0]; await wait(0.7); cam.global_position = c + (Vector3(0, 4.4, 4.0) if q[1] else Vector3(0, 3.0, 8.0)); cam.look_at(c + Vector3(0, 4.1 if q[1] else 2.5, 0)); await shot("k_" + q[2])
	b.acting = ["hold", "hold"]; b.yaw[0] = -PI * 0.5; b.yaw[1] = PI * 0.5; await wait(0.7); cam.global_position = c + Vector3(0, 3.0, 8.5); cam.look_at(c + Vector3(0, 2.5, 0)); await shot("k_pair"); quit()
## 같은 기술의 박자가 정말 늘 같은지 잰다
func rhythm():
	await skipto("tree", 0); deaf(); var b = g.boss; b.enraged = true; var p = g.player; var seen = {}; var cur = null; var t = 0.0
	while t < 40.0:
		await physics_frame; t += 1.0 / 60; p._invul = 9.0; b.hp = b.max_hp; p.global_position = p.global_position.lerp(b.global_position + (p.global_position - b.global_position).normalized() * 4.0, 0.05)
		if b._cur.is_empty(): cur = null; continue
		if not is_same(cur, b._cur): cur = b._cur; cur.t0 = t
		if b._hit and not cur.has("done"): cur.done = true; var v = seen.get(cur.id, []); v.append(snapped(t - cur.t0, 0.01)); seen[cur.id] = v
	for k in seen: print(k, " n ", seen[k].size(), " min ", seen[k].min(), " max ", seen[k].max())
	quit()

## 장면별 무게
func weigh():
	await boot(); begin(0); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await wait(1.0); await meter("city"); await shot("w_city"); var mm = g.city.motels[0]; mm.hit_cell(mm.cells.keys()[0], 1.0, Vector3.RIGHT); print("split ", mm._whole == null, " cells shown ", mm.cells.values()[3].get_child(1).visible); for q in [0, 1, 2, 3]: g._thrift(q)
	g._thrift(0); g.player._invul = 9999.0
	for id in ["tree", "mall", "cake"]:
		g.start_boss(id, false, false); await wait(3.5); g.player._invul = 9999.0; await meter(id)
	quit()
func meter(n):
	var f0 = Engine.get_frames_drawn(); var t0 = Time.get_ticks_usec(); var pr = 0.0; var ph = 0.0; var c = 0
	while Time.get_ticks_usec() - t0 < 2000000: await process_frame; pr += Performance.get_monitor(Performance.TIME_PROCESS); ph += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS); c += 1
	print(n, " fps ", int((Engine.get_frames_drawn() - f0) / 2.0), " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)), " process ms ", snapped(pr / c * 1000, 0.01), " physics ms ", snapped(ph / c * 1000, 0.01), " nodes ", Performance.get_monitor(Performance.OBJECT_NODE_COUNT))

func census():
	await boot(); begin(0); await wait(1.0); var by = {}
	for m in g.find_children("*", "GeometryInstance3D", true, false):
		if not m.is_visible_in_tree(): continue
		var q = m.get_parent(); var nm = ""
		while q != g and q != null: 
			if q.get_script() != null and q.get_script().get_global_name() != &"": nm = String(q.get_script().get_global_name()) + "/" + nm
			q = q.get_parent()
		nm += m.get_class(); var tr = 0; var sf = 1
		if m is MeshInstance3D and m.mesh: 
			sf = m.mesh.get_surface_count()
			if m.mesh is ArrayMesh:
				for s in sf: tr += (m.mesh.surface_get_array_index_len(s) if m.mesh.surface_get_array_index_len(s) > 0 else m.mesh.surface_get_array_len(s)) / 3
		elif m is MultiMeshInstance3D and m.multimesh and m.multimesh.mesh: tr = m.multimesh.instance_count * m.multimesh.mesh.get_faces().size() / 3
		var r = by.get(nm, [0, 0, 0, 0]); r[0] += 1; r[1] += sf; r[2] += tr; r[3] += 1 if m.cast_shadow != 0 else 0; by[nm] = r
	for k in by: print(k, " nodes ", by[k][0], " surfaces ", by[k][1], " tris ", by[k][2], " shadow ", by[k][3])
	quit()
func dashkeys():
	await boot(); begin(0); await wait(2.0); var p = g.player
	for combo in [[KEY_W], [KEY_W, KEY_SHIFT], []]:
		for dk in [KEY_CTRL, KEY_C]:
			p.energy = 100.0
			for k in combo: rawkey(k, true)
			await wait(0.4); var a = p.global_position; var e0 = p.energy; rawkey(dk, true); await wait(0.03); var d = p._dash; await wait(0.2); rawkey(dk, false)
			print("held ", combo.map(func(k): return OS.get_keycode_string(k)), " + ", OS.get_keycode_string(dk), " -> dash ", d > 0.0, " moved ", snapped(a.distance_to(p.global_position), 0.1), " energy ", int(e0), "->", int(p.energy))
			for k in combo: rawkey(k, false)
			await wait(0.6)
	quit()
func rawkey(k, down):
	var e = InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down
	if k != KEY_CTRL and Input.is_key_pressed(KEY_CTRL): e.ctrl_pressed = true
	Input.parse_input_event(e)

func places(): # 컷신 뒤 원위치. 인자: 보스 [skip]
	var a = OS.get_cmdline_user_args(); var id = a[1]; var skip = a.size() > 2
	await boot(); InputMap.action_erase_events("attack"); begin(0); g.start_boss(id, false, false); await wait(3.2)
	var b = g.boss; var p = g.player; p._invul = 999.0; b.lives = 2; p.hp = 60.0; p.flasks = 1
	b.position = Game.ARENA + Vector3(17, 0, 12); p.global_position = Game.ARENA + Vector3(-15, 0.1, -14)
	if id == "cake": b.enraged = true; b._reveal(); b.struck = 0
	print("before boss ", (b.position - Game.ARENA).snappedf(0.1), " player ", (p.global_position - Game.ARENA).snappedf(0.1))
	b.after_deathblow(); await wait(1.0)
	if skip: await tap("jump")
	while g.cinematic > 100.0: await process_frame
	var f = p.forward(); print("after ", "skip" if skip else "full", " boss ", (b.position - Game.ARENA).snappedf(0.1), " player ", (p.global_position - Game.ARENA).snappedf(0.1), " facing ", snapped(f.dot((b.position - p.global_position).normalized()), 0.01), " hp ", p.hp, " flasks ", p.flasks, " vis ", p.visible, " lock ", p.locked, " cam ", p._cam.current)
	p._invul = 0.0; var seen = 0
	for i in 30: await process_frame; seen += int(p._rigs[p.mode].is_visible_in_tree())
	print("santa visible frames ", seen, "/30"); await shot("pl_" + id + ("_skip" if skip else "")); await wait(4.0); print("fighting ", g.playing, " cine ", g.cinematic <= 0.0, " enraged ", b.enraged); quit()

func ending2(): # 최종 컷신은 제자리에서, 이후 게임 종료까지
	await boot(); InputMap.action_erase_events("attack"); begin(0); g.start_boss("cake", false, false); await wait(3.0); var b = g.boss; var p = g.player; p._invul = 999.0
	b.enraged = true; b._reveal(); b.lives = 1; b.fallen = 0; b.struck = 1; b.position = Game.ARENA + Vector3(17, 0, 12); b.after_deathblow(); await wait(0.5); print("ending at ", (b.position - Game.ARENA).snappedf(0.1))
	var n = 0.0
	while not g.ended and n < 48.0: await wait(0.5); n += 0.5
	print("ended ", g.ended, " after ", n); quit()

func buddies(): # 교체 뒤 남는 동료. 인자: city/tree/mall/cake
	var id = OS.get_cmdline_user_args()[1]; await boot(); begin(0); var p = g.player
	if id == "city": at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.4)
	else: g.start_boss(id, false, false); await wait(3.0); g.boss._idle = 99.0
	for turn in 2:
		p._invul = 0.0; p.hp = 100.0; g.swap_gauge = 100.0; var s0 = g.score; var h0 = g.boss.hp if g.boss else 0.0; var w0 = p.global_position; var was = p.mode
		await tap("swap"); await physics_frame; var bd = g.buddy; var b0 = bd.global_position; print(id, " turn ", turn, " was ", was, " now ", p.mode, " buddy santa ", bd._santa, " gauge ", int(g.swap_gauge))
		key("left", true); await wait(0.8); key("left", false); var far = 0.0
		await shot("bd_%s_%d" % [id, turn]); var t0 = Time.get_ticks_msec(); var hitf = 0
		while is_instance_valid(bd) and Time.get_ticks_msec() - t0 < 6000: far = max(far, bd.global_position.distance_to(b0)); hitf += int(bd._hitting); await physics_frame
		await wait(1.2); print("   player moved ", snapped(p.global_position.distance_to(w0), 0.1), " buddy travelled ", snapped(far, 0.1), " punching frames ", hitf, " score +", g.score - s0, " boss hp -", snapped(h0 - (g.boss.hp if g.boss else 0.0), 0.1), " gone ", not g.helped(), " gauge ", int(g.swap_gauge), " gifts ", g.gifts.size())
	if id == "tree":
		g.swap_gauge = 100.0; await tap("swap"); await wait(0.3); g.boss.lives = 2; g.boss.after_deathblow(); await wait(0.3); print("in cutscene: buddy ", g.helped(), " gifts ", g.gifts.size())
	quit()

func gearlook(): # 차림새와 백화점 모양
	await boot(); begin(0); g.start_boss("mall", false, false); await wait(3.0); var b = g.boss; g.hud._play.hide(); g.player.visible = false; g.cinematic = 999.0; b._idle = 999.0
	var cam = Camera3D.new(); g.add_child(cam); cam.fov = 45; cam.make_current(); var c = b.position
	cam.global_position = c + Vector3(0, 6, 24); cam.look_at(c + Vector3(0, 6.5, 0)); await wait(0.3); await shot("gm_front")
	cam.global_position = c + Vector3(16, 9, 17); cam.look_at(c + Vector3(0, 6.5, 0)); await wait(0.3); await shot("gm_side")
	var o = Game.ARENA + Vector3(0, 0, 14)
	for lv in 3:
		load("res://scripts/gear.gd").level = lv
		for i in 2:
			for back in 2:
				var r = load("res://scripts/rig.gd").santa() if i == 0 else load("res://scripts/rig.gd").rudolph(); g.add_child(r); r.position = o + Vector3((lv - 1) * 3.4 + (0.85 if i else -0.85), 0, back * 40); r.rotation.y = PI if back == 0 else 0.0
				if i == 0: r.sack.position = Vector3(0.45, 1.45, 0.75)
	for back in 2:
		cam.global_position = o + Vector3(0, 2.0, 9.5 + back * 40); cam.look_at(o + Vector3(0, 1.5, back * 40)); await wait(0.4); await shot("gg_%d" % back)
	quit()
func gearcity():
	await boot(); begin(0); g.hud._play.hide(); g.player.visible = false; var z = g.city.zones.mall; var cam = Camera3D.new(); g.add_child(cam); cam.fov = 55; cam.make_current(); cam.global_position = z.global_position + Vector3(5, 5, 22); cam.look_at(z.global_position + Vector3(0, 6, 0)); await wait(0.6); await shot("gm_city"); quit()

func combos(): # 단계별 콤보. 인자: 산타0/루돌프1
	var md = int(OS.get_cmdline_user_args()[1]); await boot(); begin(md); var G = load("res://scripts/gear.gd")
	for lv in 3:
		var id = ["tree", "mall", "cake"][lv]; g.start_boss(id, false, false); await wait(3.0); var p = g.player; var b = g.boss
		b.process_mode = Node.PROCESS_MODE_DISABLED; at(b.global_position + Vector3(0, 0.1, b.radius + 2.0), b.global_position); var seen = []; var last = ""; var t0 = Time.get_ticks_msec(); var h0 = b.hp; var n = 0
		while Time.get_ticks_msec() - t0 < 4600:
			await physics_frame; n += 1; p.hp = 100.0
			if n % 14 == 0: key("attack", true)
			elif n % 14 == 5: key("attack", false)
			if p._act != last:
				last = p._act
				if last != "": seen.append(last)
			if last in ["s4", "s5", "r5", "r6"] and p._t > {"s4": 0.2, "s5": 0.3, "r5": 0.2, "r6": 0.4}[last] and not seen.has("shot" + last): seen.append("shot" + last); await shot("co_%d_%s" % [lv, last])
		key("attack", false); print("mode ", md, " level ", G.level, " chain ", seen.filter(func(x): return not x.begins_with("shot")), " boss -", int(h0 - b.hp)); g.boss = null; b.queue_free(); await wait(0.5)
	quit()
func powerup(): # 트리 처치 뒤 도시로. 인자: 0 산타 1 루돌프
	var md = int(OS.get_cmdline_user_args()[1]); await boot(); begin(md); await raze_n(6); quiet(); g.tree_down = md == 1; var id = "mall" if md == 1 else "tree"; g.boss_mode = true; g.campaign = true; g.boss_id = id; g._home = g.city.zones[id].front(); g._to_city()
	for q in [0.7, 0.35, 0.75, 0.3, 0.3, 1.6]: await wait(q); await shot("pu%d_%d" % [md, int(g.cinematic > 0) * 100 + int(Time.get_ticks_msec() / 100) % 100]) if false else await shot("pu%d_%s" % [md, str(q).replace(".", "") + ("a" if g.cinematic > 0 else "b")])
	print("after: cam ", g.player._cam.current, " cine ", g.cinematic <= 0, " level ", load("res://scripts/gear.gd").level, " worn ", g.player._worn, " dead motels ", g.down_count(), " cake open ", g.city.zones.cake.open, " news ", g.hud._news.text); key("up", true); var a = g.player.global_position; await wait(0.7); key("up", false); print("walks ", a.distance_to(g.player.global_position) > 2.0); await wait(3.0); print("news ", g.hud._news.text); quit()

func bladehit(): # 타격 순간 칼날과 산타 몸의 거리
	await boot(); InputMap.action_erase_events("attack"); begin(0); g.start_boss("cake", false, false); await wait(3.0); var b = g.boss; var p = g.player; b.enraged = false
	var cam = Camera3D.new(); g.add_child(cam); cam.fov = 45; g.hud._play.hide()
	for id in ["turn", "whip", "arab", "lunge"]:
		for side in [1.0, -1.0]:
			p.hp = 100.0; p._invul = 0.0; p.velocity = Vector3.ZERO; at(b.pos[1] + Vector3(0, 0.1, 4.0), b.pos[1]); b.duet = false; b.who = 1; b._go("act"); b._cuts = []; b._cut_start(id, side); var w = b.CUTS[id].wind; var best = 99.0; var shot_ = false; var when = 0.0; var hp1 = -1.0
			while not b._cut.is_empty() and float(b._cut.t) < w + 0.09:
				await process_frame
				if b._cut.is_empty(): break
				var gb = b._blade.global_transform; var t = float(b._cut.t); var a0 = gb * Vector3(0, -0.8, 0); var a1 = gb * Vector3(0, -2.4, 0); var c = p.global_position
				if t > w - 0.1:
					var q = Geometry3D.get_closest_points_between_segments(a0, a1, c + Vector3(0, 0.4, 0), c + Vector3(0, 1.7, 0)); var dd = q[0].distance_to(q[1])
					if dd < best: best = dd; when = t - w
				if t > w - 0.02 and not shot_ and side > 0 and OS.get_cmdline_user_args().size() > 1:
					shot_ = true; var mid = (c + b.pos[1]) * 0.5; cam.make_current(); cam.global_position = mid + Vector3(8.5, 2.6, 1.0); cam.look_at(mid + Vector3(0, 1.8, 0)); await shot("bh_" + id)
			print(id, " side ", side, " closest blade-body ", snapped(best, 0.01), " m at ", snapped(when, 0.01), " s from hit, hp ", p.hp); b._cut = {}; b._go("rest"); await wait(0.9)
	quit()
func intros(): # 컷신 끝~전투 시작 글씨. 인자: 보스
	var id = OS.get_cmdline_user_args()[1]; await boot(); InputMap.action_erase_events("attack"); begin(0); g.start_boss(id, true, true)
	if id == "mall":
		for i in 3: await wait(0.9); await shot("in_mall_c%d" % i)
	else: await wait(1.0)
	await tap("jump"); await until(func(): return g.boss != null and g.hud._bar.visible and g.hud._play.visible, 25.0)
	for i in 5:
		await wait(0.3 if i == 0 else 0.75); await shot("in_%s_%d" % [id, i + 1]); var s = g.boss.get_node_or_null("Say"); print(id, " ", i, " banner ", snapped(g.hud._banner.modulate.a, 0.01), " say ", s.text if s else "-")
	quit()

func ride(): # 자동 추적 피버. 인자: 강화 단계 [shots]
	var a = OS.get_cmdline_user_args(); var lv = int(a[1]); await boot(); InputMap.action_erase_events("attack"); begin(0); load("res://scripts/gear.gd").level = lv; g.player.dress(); g.tree_down = lv > 0; g.mall_down = lv > 1
	if lv > 0: g.city.zones.tree.clear()
	if lv > 1: g.city.zones.mall.clear(); g.city.zones.cake.appear(); g.cake_from = g.broken
	at(Vector3(18, 0.1, 18), Vector3(18, 0, 0)); await wait(0.5); var b0 = g.broken; var d0 = g.down_count(); g.fever = 100.0; await wait(0.2); var p = g.player; var t0 = Time.get_ticks_msec(); var sp = 0.0; var n = 0; var dist = 0.0; var last = p.global_position; var slow = 0; var hi = 0.0; var orbit = 0.0; var ph = p.heading; var shots = 0; var out = 0.0; var f0 = Engine.get_process_frames()
	while g.fever_left > 0.0 and Time.get_ticks_msec() - t0 < 25000:
		await physics_frame; n += 1; var v = p.global_position.distance_to(last); dist += v; last = p.global_position; sp += p.speed; hi = maxf(hi, p.global_position.y); orbit += absf(angle_difference(ph, p.heading)); ph = p.heading; out = maxf(out, maxf(absf(last.x), absf(last.z)))
		if v < 0.05: slow += 1
		if a.size() > 2 and shots < 6 and Time.get_ticks_msec() - t0 > 700 + shots * 1300: await shot("ri%d_%d" % [lv, shots]); shots += 1
	print("level ", lv, " sec ", (Time.get_ticks_msec() - t0) / 1000.0, " couples +", g.broken - b0, " motels +", g.down_count() - d0, " avg speed ", snapped(sp / n, 0.1), " travelled ", int(dist), " still frames ", slow, "/", n, " top y ", snapped(hi, 0.1), " turns ", snapped(orbit / TAU, 0.1), " far ", int(out), " boss '", g.boss_id, "' open ", g.city.zones[g.zone_id()].open, " fps ", snapped((Engine.get_process_frames() - f0) * 1000.0 / (Time.get_ticks_msec() - t0), 1))
	await wait(1.2); print("after: mode ", p.mode, " y ", snapped(p.global_position.y, 0.1), " floor ", p.is_on_floor(), " boss '", g.boss_id, "' pos ", p3(p.global_position)); var q = p.global_position; key("down", true); await wait(0.8); key("down", false); print("walks ", snapped(q.distance_to(p.global_position), 0.1)); quit()
func cakein(): # 케이크 완성 순간 앞/안에 있을 때 들어가기
	await boot(); InputMap.action_erase_events("attack"); begin(0); g.tree_down = true; g.mall_down = true; load("res://scripts/gear.gd").level = 2; g.player.dress(); g.city.zones.tree.clear(); g.city.zones.mall.clear(); g.city.zones.cake.appear()
	var z = g.city.zones.cake
	for k in 2:
		z.open = false; z.armed = false; g.cake_from = g.broken - 89; at(Vector3(0, 0.1, -12.2) if k == 0 else Vector3(0, 0.1, -7.5), Vector3.ZERO); await wait(0.4); g.broken += 1; await wait(0.5); print("start ", ["front", "inside"][k], " open ", z.open, " armed ", z.armed, " boss '", g.boss_id, "' pos ", p3(g.player.global_position))
		if k == 1: g.player.cam_yaw = PI + g.player.heading; g.player.heading += PI; key("up", true); await wait(1.0); key("up", false); print("  stepped out dist ", snapped(z.distance(g.player.global_position), 0.1), " armed ", z.armed)
		at(g.player.global_position, Vector3.ZERO); g.player.cam_yaw = g.player.heading; key("up", true); await until(func(): return g.boss_id != "", 5.0); key("up", false); print("  entered '", g.boss_id, "' pos ", p3(g.player.global_position))
		if g.boss_id != "" and k == 0: await wait(0.5); await tap("jump"); await wait(3.0); var b = g.boss; g.boss = null; b.queue_free(); g.arena.queue_free(); g.arena = null; g.boss_mode = false; g.boss_id = ""
	quit()
