"""Separate scaling stress, selected after the primary frozen challenge."""
from v161_end_to_end_challenge import solve,grid,PROTOCOL,save,P
from v161_end_to_end_followup import run
if __name__=='__main__':
    save('stretch_protocol',dict(target=P.descriptor(grid(),{'N':7}),config=PROTOCOL,
        notes='Separate scaling stress chosen after the initial frozen three cases. Same original source with N increased, same budgets, cold catalogs. Run generic extended incumbent stage if unresolved.'))
    solve('grid7',grid(),{'N':7})
    run('grid7')
