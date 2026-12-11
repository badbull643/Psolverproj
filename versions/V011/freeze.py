import json,hashlib
rows=[
('translation','x+1','y','x**4'),('shear','x+y','y','x**2'),('triangular','x+y**2','y+1','x'),('swap','y','x','x+y'),
('squaring','x**2','y','x'),('coupled_shears','x+y**2','y+(x+y**2)**2','x'),
('multiplicative','x*y','y','x'),('singular_affine','x*y+1','y','x'),('multiplicative_shift','x*y','y+1','x'),
('fibonacci','y','x+y','x'),('henon','1-x**2+y','x','x'),('logistic','4*x*(1-x)','y','x'),
('rotation','-y','x','x'),('sign_loss','x+1','y','x**2'),('hidden_square','y**2','y+1','x'),
('product_observation','x+1','y+1','x*y'),('sum_observation','x**2','y**2','x+y'),
('hidden_growth','x+y','y**2','x'),('symmetric_cubic','x**3','y**3','x+y'),('degree_cap','x**5+y**5','x*y+1','x+y')]
obj={'description':'Same observable-only exact recurrence endpoint, polynomial maps Q^2, all real states. No claim of blind selection. V10 transfer plus diagnostics.', 'caps':{'max_delay':4,'max_iterate_degree':18,'max_iterate_terms':120,'max_candidate_degree':2,'max_candidates_per_delay':12,'wall_seconds_per_method_case':5},'cases':[dict(id=n,T=[a,b],q=q) for n,a,b,q in rows]}
s=json.dumps(obj,indent=2)+'\n'; open('protocol.json','w').write(s);open('PROTOCOL.sha256','w').write(hashlib.sha256(s.encode()).hexdigest()+'  protocol.json\n')
