"""Grade 12 Paper 2: cost accounting of a manufacturer (production cost statement, unit
costs and break-even point)."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, D, P2Drill, Pick, ceil_units, val

PRODUCTS = ["school bags", "office chairs", "leather belts", "garden benches", "hiking boots",
            "solar lanterns", "denim jackets", "clay pots"]


def _k(rng, lo, hi, step=1000):
    return D(rng.randrange(lo, hi + 1) * step)


class ProductionCostDrill(P2Drill):
    id = "g12p2-production-cost-statement"
    topic = "Cost accounting"
    title = "Production Cost Statement and abridged Income Statement"

    def build(self, seed):
        rng = random.Random(seed)
        rm_o, rm_p, rm_c = _k(rng, 40, 150), _k(rng, 600, 1800), _k(rng, 10, 60, 500)
        rm_r, rm_cl = _k(rng, 4, 40, 500), _k(rng, 40, 150)
        wages, contrib = _k(rng, 400, 1200), _k(rng, 20, 90, 500)
        indirect = _k(rng, 150, 400)
        rent, rent_pct = _k(rng, 120, 360), rng.choice([60, 70, 75, 80])
        water, water_pct = _k(rng, 40, 160, 500), rng.choice([60, 70, 80, 90])
        ins, ins_pct = _k(rng, 20, 80, 500), rng.choice([50, 60, 80])
        dep = _k(rng, 30, 150, 500)
        wip_o, wip_c = _k(rng, 20, 90), _k(rng, 20, 90)
        fg_o, fg_c = _k(rng, 50, 200), _k(rng, 50, 200)
        dmc = rm_o + rm_p + rm_c - rm_r - rm_cl
        dlc = wages + contrib
        f_rent = rent * rent_pct / 100
        f_water = water * water_pct / 100
        f_ins = ins * ins_pct / 100
        foh = indirect + f_rent + f_water + f_ins + dep
        prime = dmc + dlc
        tmc = prime + foh
        cpfg = tmc + wip_o - wip_c
        cos = fg_o + cpfg - fg_c
        sales = (cos * D(rng.choice([140, 150, 160, 175])) / 10000).quantize(D("1")) * 100
        gp = sales - cos

        def g(v, k, m):
            return val(v, k, m)

        def c_foh(v):
            return (indirect + g(v, "f_rent", f_rent) + g(v, "f_water", f_water)
                    + g(v, "f_ins", f_ins) + dep)

        def c_prime(v):
            return g(v, "dmc", dmc) + g(v, "dlc", dlc)

        def c_tmc(v):
            return g(v, "prime", prime) + g(v, "foh", foh)

        def c_cpfg(v):
            return g(v, "tmc", tmc) + wip_o - wip_c

        def c_cos(v):
            return fg_o + g(v, "cpfg", cpfg) - fg_c

        def c_gp(v):
            return sales - g(v, "cos", cos)
        items = [
            FieldSpec("f_rent", "Factory overhead note: factory share of rent", money(f_rent),
                      marks=2),
            FieldSpec("f_water", "Factory overhead note: factory share of water and electricity",
                      money(f_water), marks=2),
            FieldSpec("f_ins", "Factory overhead note: factory share of insurance", money(f_ins)),
            FieldSpec("foh", "Total factory overhead cost", money(foh), compute=c_foh),
            FieldSpec("dmc", "Direct material cost", dmc, marks=3),
            FieldSpec("dlc", "Direct labour cost", dlc, marks=2),
            FieldSpec("prime", "Prime cost", prime, compute=c_prime),
            FieldSpec("tmc", "Total manufacturing cost", money(tmc), compute=c_tmc),
            FieldSpec("cpfg", "Cost of production of finished goods", money(cpfg), marks=2,
                      compute=c_cpfg),
            FieldSpec("cos", "Cost of sales", money(cos), marks=2, compute=c_cos),
            FieldSpec("gp", "Gross profit", money(gp), compute=c_gp),
        ]
        facts = [
            ("Raw materials on 1 March 2026", fmt(rm_o)),
            ("Raw materials purchased", fmt(rm_p)),
            ("Carriage on raw materials", fmt(rm_c)),
            ("Raw materials returned to suppliers", fmt(rm_r)),
            ("Raw materials on 28 February 2027", fmt(rm_cl)),
            ("Wages of factory workers", fmt(wages)),
            ("Employer's contributions for factory workers (pension and UIF)", fmt(contrib)),
            ("Salary of the factory supervisor", fmt(indirect)),
            ("Rent for the whole building", f"{fmt(rent)}; the factory uses {rent_pct}% of the "
             "floor area"),
            ("Water and electricity for the whole building",
             f"{fmt(water)}; {water_pct}% is used in the factory"),
            ("Insurance for the whole building", f"{fmt(ins)}; {ins_pct}% relates to the factory"),
            ("Depreciation on factory equipment", fmt(dep)),
            ("Work-in-process", f"{fmt(wip_o)} on 1 March 2026; {fmt(wip_c)} on 28 February "
             "2027"),
            ("Finished goods", f"{fmt(fg_o)} on 1 March 2026; {fmt(fg_c)} on 28 February 2027"),
            ("Sales", fmt(sales)),
        ]
        notes = ("Direct material cost is opening raw materials + purchases + carriage - returns "
                 "- closing raw materials. Direct labour includes the employer's contributions "
                 "for factory workers. Only the factory's share of shared costs belongs in factory "
                 "overheads; the supervisor's salary is indirect labour. Prime cost (DMC + DLC) "
                 "plus overheads is total manufacturing cost; add opening and subtract closing "
                 "work-in-process for the cost of production of finished goods. Cost of sales "
                 "then adjusts for opening and closing finished goods.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Manufacturers makes {rng.choice(PRODUCTS)}. Prepare "
            "the figures for the Factory Overhead Cost Note, the Production Cost Statement and "
            "the abridged Income Statement for the year ended 28 February 2027.",
            facts, items, notes, rng)


class BreakEvenDrill(P2Drill):
    id = "g12p2-unit-costs-break-even"
    topic = "Cost accounting"
    title = "Unit costs and break-even point"
    plain_keys = frozenset({"bep"})

    def build(self, seed):
        rng = random.Random(seed)
        product = rng.choice(PRODUCTS)
        units = D(rng.randrange(8, 41) * 500)
        dm, dl, sd = (D(rng.randrange(60, 301)), D(rng.randrange(30, 201)),
                      D(rng.randrange(5, 41)))
        contribution = D(rng.randrange(30, 201))
        price = dm + dl + sd + contribution
        ratio = D(rng.choice([65, 75, 85, 92, 108, 115, 125])) / 100
        fixed = (contribution * units * ratio / 1000).quantize(D("1")) * 1000
        foh = (fixed * D(rng.randrange(55, 76)) / 10000).quantize(D("1")) * 100
        admin = fixed - foh
        bep = ceil_units(fixed / contribution)
        if bep == units:
            admin += 1000
            fixed += 1000
            bep = ceil_units(fixed / contribution)
        vc = dm + dl + sd
        profit = units > bep
        t_dm, t_dl, t_sd = dm * units, dl * units, sd * units
        cpu = money((t_dm + t_dl + foh) / units)

        def c_fc_unit(v):
            return money(val(v, "fixed", fixed) / units)

        def c_contrib(v):
            return price - val(v, "vc_unit", vc)

        def c_bep(v):
            return ceil_units(val(v, "fixed", fixed) / val(v, "contrib", contribution))
        items = [
            FieldSpec("vc_unit", "Variable cost per unit", vc, marks=2),
            FieldSpec("fixed", "Total fixed costs", fixed, marks=2),
            FieldSpec("fc_unit", "Fixed cost per unit", money(fixed / units), compute=c_fc_unit,
                      tolerance=D("0.01")),
            FieldSpec("cpu", "Cost of production per unit (DMC + DLC + FOH)", cpu, marks=2,
                      tolerance=D("0.01")),
            FieldSpec("contrib", "Selling price less variable cost per unit", contribution,
                      compute=c_contrib),
            FieldSpec("bep", "Break-even point (units, rounded up)", bep, marks=2,
                      compute=c_bep),
            Pick("result", "Did the business make a profit on this product?",
                 ("Yes: units produced and sold were above the break-even point" if profit else
                  "No: units produced and sold were below the break-even point"),
                 ["Yes: units produced and sold were above the break-even point",
                  "No: units produced and sold were below the break-even point"]),
            Pick("price_up", "If the selling price rises and all costs stay the same, the "
                 "break-even point will:", "Decrease", ["Decrease", "Increase", "Stay the same"],
                 marks=1),
        ]
        facts = [
            (f"Units of {product} produced and sold", f"{int(units):,}".replace(",", " ")),
            ("Selling price per unit", fmt(price)),
            ("Direct material cost", fmt(t_dm)),
            ("Direct labour cost", fmt(t_dl)),
            ("Selling and distribution cost (variable)", fmt(t_sd)),
            ("Factory overhead cost (fixed)", fmt(foh)),
            ("Administration cost (fixed)", fmt(admin)),
        ]
        notes = ("Variable costs (direct material, direct labour, selling and distribution) are "
                 "divided by the units to get a cost per unit. Fixed costs are factory overheads "
                 "plus administration costs. Break-even point = total fixed costs / (selling "
                 "price - variable cost per unit), rounded up because part of a unit cannot be "
                 "sold. Selling more units than the break-even point gives a profit; a higher "
                 "selling price lowers the break-even point.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Industries makes {product}. Use the figures for the "
            "year ended 28 February 2027.", facts, items, notes, rng,
            check=dict(units=units, bep=bep))


PCS = register(ProductionCostDrill())
BEP = register(BreakEvenDrill())
place(PCS.id, CapsPlacement(
    12, 2, 2, "Cost accounting: Production Cost Statement with notes; abridged Income Statement",
    BASE_SOURCES + ("nsc-2024-mj-p2-mg", "nsc-2024-nov-p2-mg", "nsc-2021-nov-p2-mg")))
place(BEP.id, CapsPlacement(
    12, 2, 2, "Cost accounting: analysis of cost information, unit costs and break-even point",
    BASE_SOURCES + ("nsc-2021-nov-p2-mg", "nsc-2024-nov-p2-mg")))
