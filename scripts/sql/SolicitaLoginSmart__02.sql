insert into config (empresa,chave,tipo,valor,descricao,grid) select distinct empresa, 'smartpos_tef_login','boolean','TRUE','',1::int8 from config;
