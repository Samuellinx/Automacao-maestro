insert into config (empresa,chave,tipo,valor,descricao,grid) select distinct empresa, 'smartpos_tef_login','boolean','FALSE','',1::int8 from config;
